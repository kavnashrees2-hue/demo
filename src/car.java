
    import java.util.Scanner;

public class car {

public static void main(String[] args) {
    
  Scanner sc=new Scanner(System.in);
    //int speed=sc.nextInt();
    int time=sc.nextInt();
    int distance=sc.nextInt();
    int speed=distance/time;
    System.out.println("Speed is "+speed);
    
}
}


