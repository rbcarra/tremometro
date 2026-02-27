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
##
##while successserial == 0:
##    successserial = 1
##    try:
##        ser = serial.Serial(port='COM6', baudrate=115200, timeout=1)
##        print('got serial!')
##        try:
##            serialraw = ser.readline().strip().decode("utf-8")
##            print('got serial:',serialraw)
##            try:
##                serialvalue = int(serialraw)
##                print('got data',serialvalue)
##            except:
##                print(ser.readline().strip())
##                print('could not get integer from serial')
##        except:
##            print('could not read from serial')
##    except:
##        print('serial failed!')
##        successserial = 0
##        time.sleep(5)
##
##
##def serial_reader():
##        try:
##                serialraw = ser.readline().strip().decode("utf-8")
##                serialvalue = int(serialraw)
##        except:
##                print('some eror ocurred', ser.readline())
##                serialvalue = 0
##
##        return(serialvalue)
        

## threading.Thread(target=serial_reader, daemon=True).start() ## tentemos sem threading!

##### Falso serial reader para teste:
def serial_reader():
        serialvalue = random.randint(1, 1023)
        return(serialvalue)

# To do: Salvar linha coletada, botão para iniciar coleta de linha. regua para medir distância e frequência.

# Set up the plot
record_time = time.time()
resettime_time = time.time()
fig, axs = plt.subplots(4, 1, sharex=True)
fig.subplots_adjust(hspace=0)
#title_text = fig.suptitle("Horário indisponível", fontsize=14, pad=20)
plt.subplots_adjust(left=0.2)  # Buttons go on the left side
time_data, linearx, lineary, linearz, angx, angy, angz, extensorvalue, flexorvalue = [], [], [], [], [], [], [], [], []


#axs.set_xlim(0, 2)  # Initial time window is 2 seconds
#axs.set_ylabel('Amplitude (~mV)')


#Plot ax1 -> topmost plot for accelerometer with linear acceleration/speed. linearx, lineary, linearz

line1, line2, line3 = axs[0].plot([], [], 'r-', [], [], 'g-', [], [], 'b-')
axs[0].set_ylim(-1, 1)
axs[0].set_ylabel('aceleração linear')


#Plot ax2 -> middle-upper plot for accelerometer with angular acceleration/speed. angx, angy, angz
line4, line5, line6 = axs[1].plot([], [], 'r-', [], [], 'g-', [], [], 'b-')
axs[1].set_ylim(-1, 1)
axs[1].set_ylabel('aceleração angular')
#Plot ax3 -> middle-lower plot for extensor muscle group. extensorvalue
line7 = axs[2].plot([], [], 'k-')[0]
axs[2].set_ylim(-1, 1)
axs[2].set_ylabel('grupo muscular extensor')

#Plot ax4 -> lowermost plot for flexor muscle group. flexorvalue
line8 = axs[3].plot([], [], 'k-')[0]
axs[3].set_ylim(-1, 1)
axs[3].set_ylabel('grupo muscular flexor')


# Plot settings and stuff
amplitude_min, amplitude_max = 0, 1
time_window = 2  
graficorecord = False
graficorodando = True
graficonolimits = False

# Update function for animation
def update(frame):
    global time_data, record_time, resettime_time, linearx, lineary, linearz, angx, angy, angz, extensorvalue, flexorvalue
    new_linearx = (serial_reader()-512)/1024
    new_lineary = (serial_reader()-512)/1024
    new_linearz = (serial_reader()-512)/1024
    new_angx = (serial_reader()-512)/1024
    new_angy = (serial_reader()-512)/1024
    new_angz = (serial_reader()-512)/1024
    new_extensorvalue = (serial_reader()-512)/1024
    new_flexorvalue = (serial_reader()-512)/1024
    tempoagora = datetime.now().strftime('%H:%M:%S')
    #title_text.set_text(f"Horário: {tempoagora}")
    if graficorecord == True:
        emgdata.append(((time.time() - record_time), new_linearx, new_lineary, new_linearz, new_angx, new_angy, new_angz, new_extensorvalue, new_flexorvalue))
    if graficorodando == True:
            if (time.time() - resettime_time) > time_window and graficonolimits == False:
                resettime_time = time.time()
                time_data, linearx, lineary, linearz, angx, angy, angz, extensorvalue, flexorvalue = [], [], [], [], [], [], [], [], []
            time_data.append((time.time() - resettime_time))
            linearx.append(new_linearx)
            lineary.append(new_lineary)
            linearz.append(new_linearz)
            angx.append(new_angx)
            angy.append(new_angy)
            angz.append(new_angz)
            extensorvalue.append(new_extensorvalue)
            flexorvalue.append(new_flexorvalue)
    line1.set_data(time_data, linearx)
    line2.set_data(time_data, lineary)
    line3.set_data(time_data, linearz)
    line4.set_data(time_data, angx)
    line5.set_data(time_data, angy)
    line6.set_data(time_data, angz)
    line7.set_data(time_data, extensorvalue)
    line8.set_data(time_data, flexorvalue)
    return line1, line2, line3, line4, line5, line6, line7, line8

    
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
    axs[0].set_xlim(0, time_window)
    axs[1].set_xlim(0, time_window)
    axs[2].set_xlim(0, time_window)
    axs[3].set_xlim(0, time_window)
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
