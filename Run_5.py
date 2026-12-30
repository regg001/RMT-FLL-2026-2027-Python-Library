from Robot_Class import Robot, Port

# Circular support for small tree
def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()

    bot.move_attachment(Port.B, 90, 400)

    bot.straight(450, 400)
    bot.move_attachment(Port.B, -25, 300)
    bot.straight(-135, 400)
    bot.move_attachment(Port.B, 50, 50)
    bot.straight(-200, 400)
    bot.turn_tank(-20, 60)
    bot.straight(515, 300, -20)
    bot.turn_tank(90, 70)
    bot.straight(150, 300, 90)
    bot.straight(-100, 300, 90)
    bot.turn_tank(160, 60)
    bot.straight(600, 400, 160)

    # Old route, kept for reference:
    # bot.straight(600, 300)
    # bot.turn_tank(90)
    # bot.straight(60, 100)
    # bot.straight(-270, 100)
    # bot.turn_tank(135)
    # bot.straight(150, 200)
    # bot.straight(-100, 200)
    # bot.turn_tank(120)
    # bot.straight(250, 200)
    # bot.turn_tank(180)
    # bot.straight(500, 900000)


if __name__ == "__main__":
    main()
