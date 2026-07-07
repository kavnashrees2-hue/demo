import java.util.Scanner;

public class carspeed {
    Scanner sc=new Scanner(System.in);
    int speed=sc.nextInt();
    int time=sc.nextInt();
    int distance=sc.nextInt();
    speed=distance/time;
    System.out.println("Speed is "+speed);
    
}
