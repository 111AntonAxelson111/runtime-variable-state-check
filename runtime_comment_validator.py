import sys
import json
import datetime
from pathlib import Path
from typing import Optional, List, Tuple
from icecream import ic
import inspect
import os
import inspect



def parse_paths_from_sysargs():
    if len(sys.argv) < 3:
        print("Usage: python script.py <full_path.../config.json> <full_path.../target_script.py>")
        sys.exit(1)

    config_path = Path(sys.argv[1])
    target_script_path = Path(sys.argv[2])
    try:
        out_dir= Path(sys.argv[3])
    except:
        out_dir= None

    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    if not target_script_path.exists():
        raise FileNotFoundError(f"Script not found: {target_script_path}")

    return config_path, target_script_path, out_dir

def write_default_json(json_path):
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

def get_outpath(out_dir:Path):
    output_dir = out_dir / "output_log"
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
    output_file = output_dir / f"{padded_index}_{timestamp}.jsonl"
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

       
        if not line.strip(): continue  # Skip empty lines
        if not "=" in line:continue
        if not "#" in line:continue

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
        constraint = messy_to_explicit_constraint(comment,config_path)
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
                    
                    if TERM_RESULTS:
                        if bool(res)==True:# this is for the terminal results
                            term_results_lis.append(f"{BG["black"]}{FG["green"]}  {bool(res)}  {name}{RESET}{BG["black"]}{FG["yellow"]}, {serialized}, {expr} "+" "*(n_colour_chars-len(f"  {bool(res)}  {name}, {serialized}, {expr} "))+f"{RESET}" )
                        else:
                            term_results_lis.append(f"{BG["black"]}{FG["red"]}  {bool(res)} {name}{RESET}{BG["black"]}{FG["yellow"]}, {serialized}, {expr} "+" "*(n_colour_chars-len(f"  {bool(res)} {name}, {serialized}, {expr} "))+f"{RESET}" )
                    
                    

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
TERM_RESULTS=True
LOG=True
CAT_OUT_PATH=False

config_path, target_script_path, out_dir = parse_paths_from_sysargs()
config_path:Path# this is filepath that include settings for this program and the short version mappings of constraint strings 
target_script_path:Path# this is the script that should be monitored
out_dir: None | Path#   if none this will be calculated to same dir as target_script_path

if TERM_RESULTS:
    term_results_lis=[]#here we store all lines that should be printed at the end
    n_colour_chars=60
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


if not out_dir: 
    out_dir = get_outdir(target_script_path)
out_path = Path(get_outpath(out_dir))  # example ...\output_log\007_20260409_005909.jsonl


# ---- get lines from the targeted pythonscript ---
if not target_script_path.exists():
    raise FileNotFoundError(f"Target script not found: {target_script_path}")

with target_script_path.open("r", encoding="utf-8") as fh:
    target_script_raw_lines = fh.readlines()
# -------------------------------------------------


#  that is pairs of variables and what conditions they should follow
tuples__var_constraint = get_pairs_from_script_lines(target_script_raw_lines)

tuples__var_constraint:List[Tuple[str,str]]


# now we do log constraints of the targetscript
run_and_log_constraints(tuples__var_constraint, target_script_path, out_path)


if CAT_OUT_PATH:
    try:
        with open(out_path, "r", encoding="utf-8") as file:
            print(file.read())
    except Exception as e:
        print("no outputfile was created")
        print("e",e)
    print("-----------------","\n"*9)

if TERM_RESULTS:
    for log_line in term_results_lis:
        print(log_line)

    














