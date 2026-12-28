from Robot_Class import Robot, Port

def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()
    bot.straight(600,300)
    bot.turn_tank(90)
    bot.straight(60,100)
    bot.straight(-270,100)
    bot.turn_tank(135)
    bot.straight(150,200)
    bot.straight(-100,200)
    bot.turn_tank(120)
    bot.straight(250,200)
    bot.turn_tank(180)
    bot.straight(500,900000)
    
    
    
    
    
    
    
    
    ''' 
    
    
      bot.move_attachment(Port.B, 30, 200)
        bot.straight(450,300)
        bot.move_attachment(Port.B, -25, 300)
        bot.straight(-150,200) 
        bot.move_attachment(Port.B, 70, 50)
        bot.straight(-150,200) 
        bot. straight(600,1000)
    '''
  
    
    

    

  
if __name__ == "__main__":
    main()
