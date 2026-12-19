from Robot_Class import Robot, Port

def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()
    bot.move_attachment(Port.A, 90, 90)
    """bot.turn_pivot(45,pivot_side='right')
        bot.straight(290 , 300)
    """
    

    
    
    
    
    
    
    bot.print_diagnostic_report()
  
if __name__ == "__main__":
    main()
