import sys
import json
import datetime
from pathlib import Path
from typing import Optional, List, Tuple
from icecream import ic
import inspect
import os


#TODO add so value error happen if there is no config file in same directory as this file

def parse_paths_from_sysargs():
    ###if len(sys.argv) < 3:
    ###    print("Usage: python script.py <full_path.../config.json> <full_path.../target_script.py>")
    ###    sys.exit(1)

    n_args=3 #max args allowed
    args_idxs = [argi+1 for argi in range(n_args)]
    counter=[0 for _ in range(n_args)]
    
    config_path= None
    target_script_path= None
    out_dir= None
    for i in args_idxs:
        try:
            if ".py" in sys.argv[i]:
                target_script_path= Path(sys.argv[i])
                counter[i]+=1
        except:
            aaaa=0 #do nothing
        try:
            if ".json" in sys.argv[i]:
                target_script_path= Path(sys.argv[i])
                counter[i]+=1
        except:
            aaaa=0 #do nothing
        try:
            if ".jsonl" in sys.argv[i]:
                target_script_path= Path(sys.argv[i])
                counter[i]+=1
        except:
            aaaa=0 #do nothing
    for i in counter:
        if i>1:raise ValueError("you have two paths that have same file extention\n you must have unique file extensions")
    
    #config_path = Path(sys.argv[1])
    #target_script_path = Path(sys.argv[2])


    #if not config_path.exists():
    #    raise FileNotFoundError(f"Config not found: {config_path}")

    #if not target_script_path.exists():
    #    raise FileNotFoundError(f"Script not found: {target_script_path}")

    return config_path, target_script_path, out_dir

def write_default_json(json_path):#TODO not implimented
    pass

def constraint_check(x, constraint: str) -> bool:
    try:
        caller_globals = inspect.currentframe().f_back.f_globals        
        return bool(eval(constraint, caller_globals, {"x": x})) # Provide `x` as the local variable
    except Exception as e:
        print(f"[constraint error] {e}")
        return False

def messy_to_explicit_constraint(in_string: str, json_config_path: str) -> str:
    
    # Load JSON
    with open(json_config_path, "r", encoding="utf-8") as f:
        j = json.load(f)
        j:dict

    # Extract everything between start and end markers
    try:
        constrain_data = in_string.split(j["start"])[1].split(j["end"])[0].strip()
    except Exception as e:
        print("============")
        print("exception e",e)
        print(' this failed constrain_data = in_string.split(j["start"])[1].split(j["end"])[0].strip()')
        print("we return None")
        print("============")
        return None 

    if constrain_data.startswith(j["raw-constraint-start"]):  # Raw check
        raw_constrain = constrain_data[len(j["raw-constraint-start"]):].strip()
        return raw_constrain
    else:
        return j["translations"].get(constrain_data.strip(), constrain_data)

def get_outdir(target_script_path):
    return Path(target_script_path).resolve().parent

def get_outpath(out_dir:Path,file_extension=".jsonl"):
    output_dir = out_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Find next index for jsonl files in output_dir
    def _next_index_for_dir(directory: Path, pattern_prefix_sep: str = "_") -> int:
        existing = list(directory.glob("*.jsonl"))
        max_index = 0
        for file in existing:
            base = file.stem  # filename without suffix
            prefix = base.split(pattern_prefix_sep)[0]
            if prefix.isdigit():
                num = int(prefix)
                if num > max_index:
                    max_index = num
        return max_index + 1
    
    next_index = _next_index_for_dir(output_dir)
    padded_index = f"{next_index:03d}"

    # Timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    # Output file path
    output_file = output_dir / f"{padded_index}_{timestamp}{file_extension}"#.jsonl
    out_path = output_file
    return out_path

def get_pairs_from_script_lines(target_script_raw_lines):
    """->p"""
    def get_left_of_assigment(line: str) -> Optional[str]:

        # If theres a comment marker before the first '=', treat as no assignment
        hash_idx = line.find("#")
        eq_idx = line.find("=")
        if hash_idx != -1 and hash_idx < eq_idx:
            return None

        # Skip common comparison and augmented assignment operators
        skip_ops = [
            "==", "!=", "+=", "-=", "*=", "/=", "%=", "//=", "**=",
            "&=", "|=", "^=", ">>=", "<<=", "<=", ">="
        ]
        for op in skip_ops:
            if op in line:
                return None

        # Now take left of first '='
        left = line.split("=", 1)[0].strip()
        if not left:
            return None

        # If left contains a comment marker, it's not a valid left-hand side
        if "#" in left:
            return None

        # If multiple targets (a, b = ...), take the first one
        first_target = left.split(",", 1)[0].strip()

        # If attribute assignment (obj.attr = ...), return the attribute name
        if "." in first_target:
            first_target = first_target.split(".")[-1].strip()

        # Remove type annotations if present (x: int = ...)
        if ":" in first_target:
            first_target = first_target.split(":", 1)[0].strip()

        if not first_target:
            return None

        return first_target

    tuples__var_constraint = [] # this store tuples of (constraint,var name)

    for line in target_script_raw_lines:

        # ------- exclude these lines -----------
        if not line.strip(): continue  # Skip empty lines
        if not "=" in line:continue
        if not "#" in line:continue
        # ----------------------------------------
        
        # ------- get variable ---------- 
        left_of_assigment = get_left_of_assigment(line)
        if left_of_assigment==None:continue
        variable = left_of_assigment.strip()
        # -------------------------------
        
        #---------- get the messy constraint string. This is same as comment --------
        if "#" in line:
            comment = line.split("#", 1)[1].strip()
        else:
            continue
        if comment.strip()=="":continue
        constraint = messy_to_explicit_constraint(comment,CONFIG_PATH)
        if constraint is None:continue
        #----------------------------------------------------------------------------

        tuples__var_constraint.append((variable,constraint))

    if len(tuples__var_constraint)==0:
        #raise ValueError
        return None
    else:
        return tuples__var_constraint

def run_and_log_constraints(tuples__var_constraint, target_script_path, out_path):


    # Build a mapping name -> list of constraint expressions (may be empty)
    constraints_map = {}
    if tuples__var_constraint:
        for name, expr in tuples__var_constraint:
            constraints_map.setdefault(name, []).append(expr)

    def safe_serialize(obj):
        # Prefer native JSON serializable values; otherwise use repr
        try:
            json.dumps(obj)
            return obj
        except Exception:
            try:
                return f"repr {repr(obj)}"
            except Exception:
                return "<unserializable>"

    def entries_for_scope(var_map):
        out = []
        for name, value in sorted(var_map.items()):
            serialized = safe_serialize(value)
            exprs = constraints_map.get(name)
            if exprs:
                for expr in exprs:
                    try:
                        res = constraint_check(value, expr)
                    except Exception:
                        res = False
                    out.append([name, serialized, expr, bool(res)])
                    
                    if TERM_RESULTS or TERM_RESULTS_TXT:
                        if bool(res):
                            result_fg = FG["green"]
                        else:
                            result_fg = FG["red"]

                        text = f"  {bool(res)} {name}, {serialized}, {expr} "

                        s = f'{BG["black"]}{result_fg}'
                        s += f"  {bool(res)} {name}"
                        s += RESET

                        s += f'{BG["black"]}{FG["yellow"]}'
                        s += text[len(f"  {bool(res)} {name}"):]
                        s += " " * max(0, n_colour_chars - len(text))
                        s += RESET

                        term_results_lis.append(s)
                        
                    if False:#TERM_RESULTS or TERM_RESULTS_TXT:
                        if bool(res)==True:# this is for the terminal results
                            s=''
                            s+=''
                            s+=f'{BG["black"]}{FG["green"]}'
                            s+=f'  {bool(res)} {name}'
                            s+=f'{RESET}'
                            s+=''
                            s+=f'{BG["black"]}{FG["yellow"]}'
                            s+=f', {serialized}, {expr} '
                            s+=" "*(n_colour_chars-len(f"  {bool(res)}  {name}, {serialized}, {expr} "))
                            s+=f'{RESET}'
                            s+=''
                            term_results_lis.append(s)
                            del s
                        else:
                            s=''
                            s+=f''
                            s+=f'{BG["black"]}{FG["red"]}'
                            s+=f'  {bool(res)} {name}'
                            s+=f'{RESET}'
                            s+=f''
                            s+=f'{BG["black"]}{FG["yellow"]}'
                            s+=f', {serialized}, {expr} '
                            s+=" "*(n_colour_chars-len(f"  {bool(res)} {name}, {serialized}, {expr} "))
                            s+=f'{RESET}'
                            s+=f''
                            term_results_lis.append(s)#f"{BG["black"]}{FG["red"]}  {bool(res)} {name}{RESET}{BG["black"]}{FG["yellow"]}, {serialized}, {expr} "+" "*(n_colour_chars-len(f"  {bool(res)} {name}, {serialized}, {expr} "))+f"{RESET}" 
                            del s
                    

            else:
                out.append([name, serialized, None, None])
        return out

    # Tracer function
    def tracer(frame, event, arg):
        # Only trace lines from the target script file
        try:
            filename = Path(frame.f_code.co_filename).resolve()
        except Exception:
            return tracer

        if filename != Path(target_script_path).resolve():
            return tracer

        if event == "line":
            if TERM_RESULTS:
                term_results_lis.extend(give_termcolour(f""))
                term_results_lis.append(f"")
                term_results_lis.append(f"")
                term_results_lis.extend(give_termcolour(f""))
                term_results_lis.extend(give_termcolour(f" line number {frame.f_lineno}"))
                term_results_lis.extend(give_termcolour(f""))
            # Capture raw locals and globals (no filtering)
            locals_raw = dict(frame.f_locals)
            globals_raw = dict(frame.f_globals)

            # Build snapshot structure
            snapshot_linenumber=frame.f_lineno   #we get current linenumber of execution of targetscript    
            if TERM_RESULTS:
                term_results_lis.extend(give_termcolour(f" Locals:"))
            snapshot_locals=entries_for_scope(locals_raw)  #we collect current state of runtime and maybe test conditionstring on local variable if it has constraint string, else it has None,None on constraint,check(variable,constraint)  
            if TERM_RESULTS:    
                term_results_lis.extend(give_termcolour(f""))
                term_results_lis.extend(give_termcolour(f" Globals:"))
            snapshot_globals=entries_for_scope(globals_raw)
            
            """about snapshot
            real example of snapshot
            {
                "line": 21,
                "locals": [
                            ...
                            [
                                "__name__",     #this here is a local variable of targetscript runtime       
                                "<run_path>",   #this is the state of variable serialized into json object 
                                null,
                                null
                            ],
                            ...
                            [
                                "a0",
                                0,
                                "isinstance(x, int)",
                                true
                            ],
                            [
                                "f",
                                "repr <function f at 0x000001A344E21800>",  #return f"repr {repr(obj)}" # this has #this could not be serealized into json object
                                null,
                                null
                            ]
                similar for globals



            """
            snapshot = {
                "line": snapshot_linenumber,   
                "locals": snapshot_locals,     
                "globals": snapshot_globals,
            }

            #write snapshot & \n to .jsonl logfile 
            if LOG:
                with open(str(out_path), "a", encoding="utf-8") as f:
                    json_text = json.dumps(snapshot, ensure_ascii=False, indent=4)
                    f.write(json_text)
                    f.write("\n\n")  # separate snapshots with a blank line

        return tracer

    # Ensure out_path parent exists
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Run the target script twice like the original state_logger:
    # 1) run once to perform imports without tracing
    # 2) enable tracing and run again to collect snapshots
    import runpy
    import sys
    try:
        runpy.run_path(str(target_script_path))
    except Exception:
        # If imports raise, still attempt to trace the run below; user wanted "unsafe"
        pass

    # Enable tracing and run the script to collect snapshots
    sys.settrace(tracer)
    try:
        runpy.run_path(str(target_script_path))
    finally:
        # Always disable tracing when done
        sys.settrace(None)





#flags to customize what it should do
CONFIG_PATH, TARGET_SCRIPT_PATH, OUT_DIR = parse_paths_from_sysargs()

if not OUT_DIR: 
    OUT_DIR = get_outdir(TARGET_SCRIPT_PATH)

OUT_PATH = Path(get_outpath(OUT_DIR))  # example ...\output_log\007_20260409_005909.jsonl

TERM_RESULTS_TXT_PATH = get_outpath(OUT_DIR,file_extension=".txt")

if not CONFIG_PATH:
    CONFIG_PATH = Path(__file__).resolve().parent / "config.json"

CONFIG_PATH:Path# this is filepath that include settings for this program and the short version mappings of constraint strings 
TARGET_SCRIPT_PATH:Path# this is the script that should be monitored
OUT_DIR: Path# if none this will be calculated to same dir as target_script_path
OUT_PATH: Path #this is the path we write the output log to   
TERM_RESULTS_TXT_PATH:Path #this is the path we write terminal output log to  





with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    j = json.load(f)
    j:dict

if j["term-results"] == "True":
    TERM_RESULTS = True
elif j["term-results"] == "False":
    TERM_RESULTS = False
else:
    raise ValueError

if j["term-results-txt"] == "True":
    TERM_RESULTS_TXT = True
elif j["term-results-txt"] == "False":
    TERM_RESULTS_TXT = False
else:
    raise ValueError



if j["log"] == "True":
    LOG = True
elif j["log"] == "False":
    LOG = False
else:
    raise ValueError

if j["print-out-path-content"] == "True":
    PRINT_OUT_PATH_CONTENT = True
elif j["print-out-path-content"] == "False":
    PRINT_OUT_PATH_CONTENT = False
else:
    raise ValueError


if j["run-final-exec-loop"] == "True":
    RUN_FINAL_EXEC_LOOP = True
elif j["run-final-exec-loop"] == "False":
    RUN_FINAL_EXEC_LOOP = False
else:
    raise ValueError






if TERM_RESULTS or TERM_RESULTS_TXT:
    term_results_lis=[] #here we store all lines that should be printed at the end
    import shutil
    terminal_width = shutil.get_terminal_size().columns
    n_colour_chars = terminal_width // 2
    
    #n_colour_chars=60
    RESET="\x1b[0m"
    FG = {                # ANSI color foreground
        "black":   "\x1b[30m",
        "red":     "\x1b[31m",
        "green":   "\x1b[32m",
        "yellow":  "\x1b[33m",
        "blue":    "\x1b[34m",
        "magenta": "\x1b[35m",
        "cyan":    "\x1b[36m",
        "white":   "\x1b[37m",
        "reset":   "\x1b[39m",
    }
    BG = {                 # ANSI color background
        "black":   "\x1b[40m",
        "red":     "\x1b[41m",
        "green":   "\x1b[42m",
        "yellow":  "\x1b[43m",
        "blue":    "\x1b[44m",
        "magenta": "\x1b[45m",
        "cyan":    "\x1b[46m",
        "white":   "\x1b[47m",
        "gray":    "\x1b[100m",   # bright black / gray
        "reset":   "\x1b[49m",
    }       
    def give_termcolour(s: str, n:int = n_colour_chars, fg: str = "yellow", bg: str = "black"):

        # Resolve chosen colors
        fg_code = FG.get(fg, "") if fg else ""
        bg_code = BG.get(bg, "")

        lines = s.split("\n")
        out = []

        for line in lines:
            # pad if needed
            if len(line) < n:
                line = line + " " * (n - len(line))

            prefix = line[:n]
            rest = line[n:]

            colored_prefix = f"{bg_code}{fg_code}{prefix}{RESET}"
            out.append(colored_prefix + rest)

        return out





#TODO clean up in namespace so target script so variables in current script dont interfere with target script






#-------main thing we do-------------

# 1. get lines from the target script.
target_script_raw_lines: List[str]
if not TARGET_SCRIPT_PATH.exists():
    raise FileNotFoundError(f"Target script not found: {TARGET_SCRIPT_PATH}")
with TARGET_SCRIPT_PATH.open("r", encoding="utf-8") as fh:
    target_script_raw_lines = fh.readlines()


# 2. parse condition pairs from comments
#    that is pairs of variables and what conditions they should follow.
tuples__var_constraint: List[Tuple[str,str]]
tuples__var_constraint = get_pairs_from_script_lines(target_script_raw_lines)

# 3. Execute script with condition pairs.
#    Now we do log constraints of the targetscript.
run_and_log_constraints(tuples__var_constraint, TARGET_SCRIPT_PATH, OUT_PATH)

#-------main thing we do-------------




if PRINT_OUT_PATH_CONTENT:
    try:
        with open(OUT_PATH, "r", encoding="utf-8") as file:
            print(file.read())
    except Exception as e:
        print("no outputfile was created")
        print("e",e)
    print("-----------------","\n"*9)

if TERM_RESULTS:
    for log_line in term_results_lis:
        print(log_line)

if TERM_RESULTS_TXT:
    wcontent = "\n".join(term_results_lis)
    with open(TERM_RESULTS_TXT_PATH,"w",encoding="utf-8") as f:
        f.write(wcontent)





if RUN_FINAL_EXEC_LOOP: 
    while True:
        try:
            print('type "exit" to exit \nelse write strings that be thrown into use exec() here')
            code_string=input('>')
            if "exit" == code_string.lower().strip():
                break
            exec(code_string)
        except Exception as e:
            ic(e) 




