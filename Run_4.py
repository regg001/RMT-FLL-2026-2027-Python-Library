from Robot_Class import Robot, Port

# Keystone Species + Leafcutter Frenzy + Part 2 of that mission too
def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()

    bot.straight(600, 400)
    bot.turn_tank(44, 30)
    bot.straight(160, 300)
    bot.move_attachment(Port.A, 40, 400)
    bot.straight(-285, 300)
    bot.turn_tank(-5, 30)
    bot.straight(150, 300)
    bot.straight(-80, 500)
    bot.straight(60, 200)
    bot.straight(-100, 200)
    bot.turn_tank(-48, 30)
    bot.straight(260, 300)
    bot.turn_tank(-135, 30)
    bot.straight(-180, 100)
    bot.straight(100, 300)
    bot.turn_tank(135, 30)
    bot.straight(600, 900)

    bot.print_diagnostic_report()


if __name__ == "__main__":
    main()
