from Robot_Class import Robot, Port
# Grab seed lifting branch for small seed + window to the past
def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()

    
   
  

   
    bot.straight(600, 300)
    bot.turn_tank(90)
    bot.straight(90, 150)
    bot.straight(-280, 150)
    bot.turn_tank(135)
    bot.straight(50, 200)
    bot.straight(-70, 200)
    bot.turn_tank(128)
    bot.straight(700, 2000)
 
 
if __name__ == "__main__":
    main()
