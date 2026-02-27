import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Button, TextBox
import time
from PIL import Image
from datetime import datetime
# import threading  ## vamos tentar manter em um core para depois passar para raspberry sem problemas
import serial
import random  # apeans para teste! depois tirar


# initializing
serialvalue = 0
successserial = 0

##while successserial == 0:
##    successserial = 1
##    try:
##        ser = serial.Serial(port='COM6', baudrate=115200, timeout=1)
##        print('got serial!')
##        try:
##            serialraw = ser.readline().strip().decode("utf-8")
##            print('got serial',serialraw)
##            try:
##                serialvalue = int(serialraw)
##                print('got data',serialvalue)
##            except:
##                print('could not get integer from serial')
##        except:
##            print('could not read from serial')
##    except:
##        print('serial failed!')
##        successserial = 0
##        time.sleep(5)
        
##
##def serial_reader():
##        serialraw = ser.readline().strip().decode("utf-8")
##        serialvalue = int(serialraw)
##        return(serialvalue)

## threading.Thread(target=serial_reader, daemon=True).start() ## tentemos sem threading!

##### Falso serial reader para teste:
def serial_reader():
        serialvalue = random.randint(1, 1023)
        return(serialvalue)

# To do: Salvar linha coletada, botão para iniciar coleta de linha. regua para medir distância e frequência.

# Set up the plot
start_time = time.time()
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.35)  # Adjust to make space for buttons
x_data, y_data = [], []
line, = ax.plot([], [], lw=2)

ax.set_xlim(0, 2)  # Initial time window is 2 seconds
ax.set_ylim(0, 1)  # Initial amplitude between 0 and 1
ax.set_xlabel('Time (s)')
ax.set_ylabel('Amplitude')
title_text = ax.set_title("Current Time: --:--:--", fontsize=14, pad=20)
graficoligado = 0

# Amplitude limits
amplitude_min, amplitude_max = 0, 1
time_window = 2  # Default X-axis range (2 seconds)

# Update function for animation
def update(frame):
    global x_data, y_data, start_time, serialvalue
    new_value = (serial_reader()-512)/1024
    tempoagora = datetime.now().strftime('%H:%M:%S')
    title_text.set_text(f"Current Time: {tempoagora}")
    if graficoligado == 0:
        x_data.append(time.time() - start_time)
        y_data.append(new_value)


        # Keep only the last time_window of data and reset time window
#        if len(x_data) > time_window * 1000:
#            x_data = x_data[-int(time_window * 1000):]
#            y_data = y_data[-int(time_window * 1000):]
        if (time.time() - start_time) > time_window:
            start_time = time.time()
            x_data, y_data = [], []          
        line.set_data(x_data, y_data)
        return line,
    else:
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

def ligargrafico(event):
    global graficoligado
    if graficoligado == 0:
        graficoligado = 1
    else:
        graficoligado = 0
    return graficoligado

# Create buttons and widgets
ax_increase = plt.axes([0.1, 0.2, 0.1, 0.075])  # [left, bottom, width, height]
ax_decrease = plt.axes([0.21, 0.2, 0.1, 0.075])
btn_freezeplace = plt.axes([0.32, 0.2, 0.1, 0.075])
btn_takepictureplace = plt.axes([0.43, 0.2, 0.1, 0.075])
ax_textbox = plt.axes([0.6, 0.2, 0.4, 0.05])

btn_increase = Button(ax_increase, 'Zoom out')
btn_decrease = Button(ax_decrease, 'Zoom in')
btn_freeze = Button(btn_freezeplace, 'Congelar')
btn_takepicture = Button(btn_takepictureplace, 'Registrar')
textbox = TextBox(ax_textbox, ' ', initial="Moricarra tremômetro v 0.1")

# Attach amplitude button callbacks
btn_increase.on_clicked(increase_amplitude)
btn_decrease.on_clicked(decrease_amplitude)
btn_freeze.on_clicked(ligargrafico)
btn_takepicture.on_clicked(takepictureevent)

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
