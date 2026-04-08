

def f():
    x0=0  
    x0+=1
    x0+=1

    x1=0
    x1+=1
    x1+=1

    x2=x0+x1
    x2+=1

    return x2 
    
a0=0#<|int|>
a0+=1
a0+=1.0
a0+=1
a0+=1
a0+=1

a1=0#<| r (isinstance(x,int) and x>4) |>
a1+=1
a1+=1
a1+=1
a1+=1
a1+=1

print("hello")

sista = f() ###r  <|  r x > 5 |> 

sista+=1
sista+=1
sista+=1




import numpy as np
arr=np.array([1,2,3,4,5]) #r  <| sum(x) < 5 |>
arr=np.array([1,2,3,4,5]) #r  <| sum(x) < 14 |>
arr=np.array([1,2,3,4,5]) #r  <| sum(x) < 18 |>
arr[0]=100
arr[-1]=0
arr[-2]=0
arr[-3]=0
arr[-4]=0
arr[-5]=0

arr=np.array([1,2,3,4,5])
arr=np.roll(arr,1) # <| sum(x) |>
