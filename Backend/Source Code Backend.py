import functions_framework
import datetime
import pytz
from flask import Flask, request
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
import telebot

bot = telebot.TeleBot('#YOUR_TELEGRAM_BOT_TOKEN')  # ganti dengan token bot telegram Anda

def send_message(chat_id, message):
    bot.send_message(chat_id=chat_id, text=message)

def get_available_row(spreadsheet_id, sheet_name, creds):
  """Gets the first available row in the specified sheet."""

  service = build('sheets', 'v4', credentials=creds)  

  sheet_range = f'{sheet_name}!A:Z' 
  result = service.spreadsheets().values().get(
      spreadsheetId=spreadsheet_id, range=sheet_range).execute()

  values = result.get('values', [])
  if not values:
    return 1  


  for i, row in enumerate(values, 1):  
    if not any(row):
      return i + 1  
  return len(values) + 1

@functions_framework.http
def hello_http(request):

    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    SERVICE_ACCOUNT_FILE = 'keys.json' #keys.json berisi kredensial akun IAM Google Cloud Anda

    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)

    SPREADSHEET_ID = #'1QK3y3Yk2bX6bX2Y1vQ1Z0Z0Z0Z0Z0Z0Z0Z0Z0Z0Z0'  #ganti dengan ID spreadsheet Anda
    RANGE_NAME = 'inputapi!A2:E2'  
    SHEET_NAME = 'inputapi'

    request_json = request.get_json(silent=True)
    request_args = request.args
    data = request_json

    if 'id_card' not in data:
        return 'Tidak ada Data Id Card. Data ditolak', 400  # Bad Request
    if 'status_kehadiran' not in data:
        return 'Tidak ada Status Kehadiran. Data Ditolak', 400  # Bad Request
    
    id_card = str(data['id_card'])
    kehadiran = data['status_kehadiran']
    tz = pytz.timezone('Asia/Jakarta')
    now = datetime.datetime.now(tz)

    tanggal = now.strftime("%Y-%m-%d") 
    jam = now.strftime("%H:%M:%S")

    cekrow = get_available_row(SPREADSHEET_ID,SHEET_NAME,creds)
    values = [[str(cekrow-2),tanggal,jam,id_card,'=XLOOKUP(D'+str(cekrow-1)+';Sheet2!$A:$A;Sheet2!$B:$B;"Tidak Ditemukan")',kehadiran]]  # Replace '*' with appropriate placeholder
    body = {'values': values}

    RANGE_NAME2 = 'Sheet2!A2:E'
    result = service.spreadsheets().values().get(
             spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME2).execute()
    data_sheet = result.get('values', [])

    found = False
    returndata = {}
    for row in data_sheet:
      if row[0] == id_card:
        found = True
        submit = service.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME,
        valueInputOption='USER_ENTERED', body=body).execute()
        try:
          penerima = row[1]
          recipient_chat_id = int(row[2])
        except:
          returndata = {
          'status': 'success',
          'penerima': penerima,
          'kehadiran' : kehadiran,
          'message': 'Datamu Berhasil Disimpan. Tetapi tidak ada notifikasi di telegram ya.',
          'bagian': row[3],
          }
          break
        else:
          message_text = 'Halo. ' + row[1] +' Sudah Absen '+kehadiran+' Hari Ini.'
          send_message(str(recipient_chat_id), message_text)
          returndata = {
          'status': 'success',
          'penerima': penerima,
          'kehadiran' : kehadiran,
          'message': 'Datamu Berhasil Disimpan, dan Notifikasi Sudah Dikirimkan via Telegram.',
          'bagian': row[3],
          }
          break
    
    if found is False:
        returndata = {
          'status': 'success',
          'penerima': 'Data Tidak Dikenali.',
          'message': 'Datamu Tidak Dikenali. Harap Hubungi Tim IT Jika ini adalah sebuah kesalahan.',
          'bagian': '',
          'kehadiran' : '',
        }

    return returndata