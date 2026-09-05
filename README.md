
**  what it is: **

This is supposed to be an tool for debugging, testing out your code behave as you want it to behave. Also an thing that can be beneicial is that it is comments writing more detail of how the variable is in the code.



**Example how it can be used:**

You have a script your working on. here we call this script "test1_target_script.py"

Then you write comments on lines of variable assigments describing and condition that should be placed on the variable, then you run python runtime_comment_validator.py with two arguments path of script you work with and the path of jsonfile containing settings.

You write in terminal:

python runtime_comment_validator.py ".\test1_config.json" ".\test1_target_script.py" 

This makes test1_target_script.py run and you get info if there was any times variable dident follow condition
