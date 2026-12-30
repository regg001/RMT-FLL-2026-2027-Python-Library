from Robot_Class import Robot, Port
# Circular support for small tree
def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()

    bot.move_attachment(Port.B, 95, 200)
    
    bot.straight(450, 300)
    bot.move_attachment(Port.B, -25, 300)
    bot.straight(-150, 200)
    bot.move_attachment(Port.B, 60, 50)
    bot.straight(-250, 200)
  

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
