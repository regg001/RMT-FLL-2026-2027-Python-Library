from Robot_Class import Robot, Port
### Flip the Rock

def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()
    bot.straight(250,150)
    
    bot.print_diagnostic_report()
    bot.voltage_report()
if __name__ == "__main__":
    main()

