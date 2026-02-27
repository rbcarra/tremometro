import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Button, TextBox, CheckButtons
import time
from PIL import Image
from datetime import datetime
# import threading  ## vamos tentar manter em um core para depois passar para raspberry sem problemas
import serial
import random  # apeans para teste! depois tirar
import csv


# initializing
serialvalue = 0
successserial = 0
print(time.time())
print(datetime.now())
emgdata = []

while successserial == 0:
    successserial = 1
    try:
        ser = serial.Serial(port='COM6', baudrate=115200, timeout=1)
        print('got serial!')
        try:
            serialraw = ser.readline().strip().decode("utf-8")
            print('got serial:',serialraw)
            try:
                serialvalue = int(serialraw)
                print('got data',serialvalue)
            except:
                print(ser.readline().strip())
                print('could not get integer from serial')
        except:
            print('could not read from serial')
    except:
        print('serial failed!')
        successserial = 0
        time.sleep(5)


def serial_reader():
        try:
                serialraw = ser.readline().strip().decode("utf-8")
                serialvalue = int(serialraw)
        except:
                print('some eror ocurred', ser.readline())
                serialvalue = 0

        return(serialvalue)
        

## threading.Thread(target=serial_reader, daemon=True).start() ## tentemos sem threading!

##### Falso serial reader para teste:
##def serial_reader():
##        serialvalue = random.randint(1, 1023)
##        return(serialvalue)

# To do: Salvar linha coletada, botão para iniciar coleta de linha. regua para medir distância e frequência.

# Set up the plot
record_time = time.time()
resettime_time = time.time()
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.35)  # Adjust to make space for buttons
line, = ax.plot([], [], lw=2)
x_data, y_data = [], []
ax.set_xlim(0, 2)  # Initial time window is 2 seconds
ax.set_ylim(0, 1)  # Initial amplitude between 0 and 1
ax.set_xlabel('Time (s)')
ax.set_ylabel('Amplitude')
title_text = ax.set_title("Current Time: --:--:--", fontsize=14, pad=20)
graficorecord = False
graficorodando = True
graficonolimits = False

# Amplitude limits
amplitude_min, amplitude_max = 0, 1
time_window = 2  # Default X-axis range (2 seconds)

# Update function for animation
def update(frame):
    global x_data, y_data, record_time, serialvalue, resettime_time
    new_value = (serial_reader()-512)/1024
    tempoagora = datetime.now().strftime('%H:%M:%S')
    title_text.set_text(f"Current Time: {tempoagora}")
    if graficorecord == True:
        emgdata.append(((time.time() - record_time), new_value))
    if graficorodando == True:
            if (time.time() - resettime_time) > time_window and graficonolimits == False:
                resettime_time = time.time()
                x_data, y_data = [], []
            x_data.append((time.time() - resettime_time))
            y_data.append(new_value)
    line.set_data(x_data, y_data)
    return line,

    
# Button callbacks to change amplitude axis
def increase_amplitude(event):
    global amplitude_max
    amplitude_max += 0.1
    ax.set_ylim(amplitude_min, amplitude_max)
    plt.draw()

def decrease_amplitude(event):
    global amplitude_max
    amplitude_max = max(amplitude_max - 0.1, 0.1)
    ax.set_ylim(amplitude_min, amplitude_max)
    plt.draw()

def takepictureevent(event):
    # Create a filename with the current timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    image_filename = f'current_plot_{timestamp}.png'

    # Save the plot to a file
    fig.savefig(image_filename)
    print(f"Plot saved as {image_filename}")

    # Display the saved image in a new window
    img = Image.open(image_filename)
    img.show()

# Button callbacks to change X-axis range
def set_time_window(new_time_window):
    global time_window
    time_window = new_time_window
    ax.set_xlim(0, time_window)
    plt.draw()

def ligarrecordf(event):
    global graficorecord, record_time
    if graficorecord == False:
        graficorecord = True
        record_time = time.time()
        emgdata.append((datetime.now(),"inicio"))
    else:
        graficorecord = False
        emgdata.append((datetime.now(),"final"))
    return

def savetocsv(event):
        with open("emg_data.csv", "w", newline="") as csvfunctionwriterturbovariable:
            writer = csv.writer(csvfunctionwriterturbovariable)
            writer.writerow(["timestamp", "value"])
            writer.writerows(emgdata)

        print("Data saved to emg_data.csv")

def markcsv(event):
        emgdata.append((datetime.now(),"EVENTO"))

def graficorodandof(event):
        global graficorodando
        graficorodando = not graficorodando

def nolimitsf(event):
        global graficonolimits
        graficonolimits = not graficonolimits

# Create buttons and widgets
btn_nolimitsplace = plt.axes([0.1, 0.2, 0.1, 0.075])  # [left, bottom, width, height]
btn_graficorodandoplace = plt.axes([0.21, 0.2, 0.1, 0.075])
btn_recordplace = plt.axes([0.32, 0.2, 0.15, 0.075])
btn_takepictureplace = plt.axes([0.48, 0.2, 0.1, 0.075])
ax_textbox = plt.axes([0.6, 0.2, 0.4, 0.05])
savetocsvbtn = plt.axes([0.7, 0.15, 0.3, 0.05])
markcsvbtn = plt.axes([0.7, 0.10, 0.3, 0.05])

btn_savetocsv = Button(savetocsvbtn, 'Salvardados')
btn_markccsv = Button(markcsvbtn, 'EVENTO')
btn_nolimits = Button(btn_nolimitsplace, 'Coleta longa')
btn_graficorodando = Button(btn_graficorodandoplace, 'Pausa')
btn_record = CheckButtons(btn_recordplace, ["Gravacao"])
btn_takepicture = Button(btn_takepictureplace, 'Foto')
textbox = TextBox(ax_textbox, ' ', initial="Moricarra tremômetro v 0.1")

# Attach amplitude button callbacks
btn_nolimits.on_clicked(nolimitsf)
btn_graficorodando.on_clicked(graficorodandof)
btn_record.on_clicked(ligarrecordf)
btn_takepicture.on_clicked(takepictureevent)
btn_savetocsv.on_clicked(savetocsv)
btn_markccsv.on_clicked(markcsv)

# Create buttons for X-axis time range
button_positions = [0.05, 0.15, 0.25, 0.35, 0.45, 0.55]
time_ranges = [0.1, 0.5, 1, 2, 5, 10]
buttons = []

for i, (pos, t_range) in enumerate(zip(button_positions, time_ranges)):
    ax_button = plt.axes([pos, 0.05, 0.08, 0.075])
    button = Button(ax_button, f'{t_range}s')
    button.on_clicked(lambda event, t_range=t_range: set_time_window(t_range))
    buttons.append(button)

# Animate the plot
ani = animation.FuncAnimation(fig, update, blit=True, interval=1)
plt.show()
