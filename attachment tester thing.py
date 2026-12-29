from Robot_Class import Robot, Port


def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()
    bot.move_attachment(Port.A, 200, 600)
    
    bot.print_diagnostic_report()
    bot.voltage_report()


if __name__ == "__main__":
    main()

