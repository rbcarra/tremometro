import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Button

# Initialize serial port - replace with your port and baudrate
ser = serial.Serial('COM3', 115200, timeout=1)

# Initial plot setup
fig, ax = plt.subplots()
line, = ax.plot([], [], lw=2)
ax.set_ylim(0, 1)  # Assuming 'valor' ranges from 0 to 1
xdata, ydata = [], []

# Function to read data from serial port
def read_serial():
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8').rstrip()
        try:
            return float(line)
        except ValueError:
            return None

# Initialization function for animator
def init():
    ax.set_xlim(0, 10)  # Initial x-axis limit
    del xdata[:]
    del ydata[:]
    line.set_data(xdata, ydata)
    return line,

# Animation update function
def update(frame):
    valor = read_serial()
    if valor is not None:
        xdata.append(frame)
        ydata.append(valor)
        xmin, xmax = ax.get_xlim()

        if frame >= xmax:
            ax.set_xlim(xmin, 2*xmax)
            ax.figure.canvas.draw()
        
        line.set_data(xdata, ydata)

    return line,

# Button event handlers
def zoom_in(event):
    xmin, xmax = ax.get_xlim()
    ax.set_xlim(xmin, xmax/2)
    plt.draw()

def zoom_out(event):
    xmin, xmax = ax.get_xlim()
    ax.set_xlim(xmin, 2*xmax)
    plt.draw()

# Adding buttons
ax_zoom_in = plt.axes([0.7, 0.05, 0.1, 0.075])
ax_zoom_out = plt.axes([0.81, 0.05, 0.1, 0.075])
btn_zoom_in = Button(ax_zoom_in, 'Zoom In')
btn_zoom_out = Button(ax_zoom_out, 'Zoom Out')
btn_zoom_in.on_clicked(zoom_in)
btn_zoom_out.on_clicked(zoom_out)

# Animator
ani = animation.FuncAnimation(fig, update, init_func=init, blit=True, interval=10)

plt.show()
