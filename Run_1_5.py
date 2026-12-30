from Robot_Class import Robot, Port
#### Exploding Seeds
def main():
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()
    bot.move_attachment(Port.A, -60, 90)
    bot.turn_pivot(45,pivot_side='right')
    bot.straight(336, 300)
    bot.move_attachment(Port.A, 75, 300)
    bot.straight(-340, 600)
    
    

    
    
    
    
    
    
    bot.print_diagnostic_report()
  
if __name__ == "__main__":
    main()
