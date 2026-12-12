from Robot_Class import Robot, Port

def main():
    bot = Robot()
    bot.gyro_reset()
   # bot.straight(400,200)
    bot.turn_curve(90, 50, 0.5)

    bot.print_diagnostic_report()
  

if __name__ == "__main__":
    main()
