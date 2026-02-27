import serial

# initializing
serialvalue = 0
ser = serial.Serial('COM5', 115200)

serialvalue = ser.readline().strip().decode("utf-8")
print(serialvalue)
