
### **What it is:**

This is supposed to be an tool for debugging, testing out your code behave as you want it to behave. Also an thing that can be beneicial is that it is comments writing more detail of how the variable is in the code.

--- 

### **How it can be used**

In terminal you are relative to runtime_comment_validator.py and test1_config.json and test1_target_script.py.

Then you write in terminal:

python runtime_comment_validator.py test1_config.json test1_target_script.py 

This will make runtime_comment_validator.py with input of test1_target_script.py  test1_config.json 

---

### **Other way it can be used**

At first you are in working dir of setup.ps1 and then run setup.ps1. After that you can do following:


You are in any working directory in terminal, in working directory you have test1_target_script.py

Then you write "check test1_target_script.py". This will make code run with the default config.

---

### **More detailed explaination of how it can be used:**

You have a script your working on. Here we call this script "test1_target_script.py"

Then you write comments on lines of variable assigments describing and condition that should be placed on the variable, then you run python runtime_comment_validator.py with two arguments path of script you work with and the path of jsonfile containing settings.

You write in terminal:

python runtime_comment_validator.py test1_config.json test1_target_script.py 

This makes test1_target_script.py run and you get info if there was any times variable dident follow condition

---

### **Other more detailed explaination of how it can be used:**

You can also run setup.py
This will open explorer and make you select an place where you can store absolute relative paths.
setup.py then writes an batfile there containing absolute paths of config and runtime_comment_validator path.

What setup.ps1 also does it so this runtime_comment_validaor can be used from any working directory in the computer. It writes to computers enviroment variable.

After it is setup.ps1 is run you can be in anywhere in terminal and input into it:

"check relative_target_file_path.py" 

Then that will be interprited by terminal equally to:

"python absoulte/path/runtime_comment_validator.py relative_target_file_path.py"

NOTE here we are in terminals working directory of relative_target_file_path.py



---

### **What does the files do**

The important ones are:
runtime_comment_validator.py
config.json
setup.ps1


The rest of the files are for this test that system would work as intended with terminal

