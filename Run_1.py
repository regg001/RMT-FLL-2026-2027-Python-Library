from Robot_Class import Robot, Port
### Drone Survey
def main():
    bot = Robot()
    bot.gyro_reset()
    bot.straight(580,250)
    bot.turn_tank(-70,50)
    bot.turn_tank(0,50)
    bot.straight(-650,2000)  
    
    
    
    
    
    
    
    
    
    
    
    
    bot.print_diagnostic_report()
  
if __name__ == "__main__":
    main()
