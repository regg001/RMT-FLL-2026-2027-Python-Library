from Robot_Class import Robot, Port
# Keystone Species + Leafcutter Frenzy + Part 2 of that mission too 
def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()

    bot.straight(600,400)
    bot.turn_tank(44,30)
    bot.straight(170,200)
    bot.move_attachment(Port.A, 40, 400)
    bot.straight(-285,200)
    bot.turn_tank(-5,30)
    bot.straight(190,300)
    bot.straight(-120,500)
    bot.straight(60,200)
    bot.straight(-100,200)
    bot.turn_tank(-48,30)
    bot.straight(260,200)
    bot.turn_tank(-135,30)
    bot.straight(-240,100)
    bot.straight(100,120)
    bot.turn_tank(140,30)
    bot.straight(600,900)











    """
   """ 
    bot.print_diagnostic_report()

if __name__ == "__main__":
    main()
