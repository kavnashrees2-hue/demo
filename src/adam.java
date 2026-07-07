import java.util.Scanner;

public class adam {
    public static void main(String[] args) {
        Scanner sc=new Scanner(System.in);
        int total=sc.nextInt();
        int perperson=sc.nextInt();
        int person=sc.nextInt();
        int required= person*perperson;
        if(required<=total)
        {
            int remaining=total-required;

            System.out.println("total no of apples given"+required);
            System.out.println("total no of apples having with him"+remaining);

        }
        else{
            System.out.println("he cannot donate");
        }
    }
}
