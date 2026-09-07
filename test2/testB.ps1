# p q n m  are for mesureing diffrences in number of items in output folder




if (!(Test-Path "./output")){
    mkdir output
}
if (!(Test-Path "../output")){
    mkdir ../output
}



$validator = "..\runtime_comment_validator.py"

$rel_target_script_1 = "..\test1_target_script.py"
$abs_target_script_1 = (Get-Item "..\test1_target_script.py").FullName

$rel_target_script_2 = "test2_target_script.py"
$abs_target_script_2 = (Get-Item ".\test2_target_script.py").FullName

$rel_config_1 = "..\config.json"
$abs_config_1 = (Get-Item "..\config.json").FullName

$rel_config_2 = "..\test1_config_2.json"
$abs_config_2 = (Get-Item "..\test1_config_2.json").FullName

$rel_config_3 = "test1_config_3.json"
$abs_config_3 = (Get-Item ".\test1_config_3.json").FullName




$n = @(Get-ChildItem -Path .\output -Filter '*.jsonl' -File -ErrorAction Stop | Where-Object { $_.Length -gt 0 })
echo "...... "
echo "...... "
echo "...... Found $($n.Count) non-empty .jsonl files in the .\test2\output directory."


$p = @(Get-ChildItem -Path ..\output -Filter '*.jsonl' -File -ErrorAction Stop | Where-Object { $_.Length -gt 0 })
echo "...... "
echo "...... "
echo "...... Found $($p.Count) non-empty .jsonl files in the root output directory."


$hide_output = ""

echo "...... "
echo "...... wait 5s"


# target 2
python $validator $rel_target_script_2 > $hide_output
python $validator $abs_target_script_2 > $hide_output

# target 1
python $validator $abs_target_script_1 > $hide_output


# config 1 + target 2 / target 1

python $validator $rel_config_1 $rel_target_script_2 > $hide_output
python $validator $rel_config_1 $abs_target_script_2 > $hide_output
python $validator $rel_config_1 $abs_target_script_1 > $hide_output

python $validator $abs_config_1 $rel_target_script_2 > $hide_output
python $validator $abs_config_1 $abs_target_script_2 > $hide_output
python $validator $abs_config_1 $abs_target_script_1 > $hide_output


# config 2 + target 2 / target 1

python $validator $rel_config_2 $rel_target_script_2 > $hide_output
python $validator $rel_config_2 $abs_target_script_2 > $hide_output
python $validator $rel_config_2 $abs_target_script_1 > $hide_output

python $validator $abs_config_2 $rel_target_script_2 > $hide_output
python $validator $abs_config_2 $abs_target_script_2 > $hide_output
python $validator $abs_config_2 $abs_target_script_1 > $hide_output


# config 3 + target 2 / target 1

python $validator $rel_config_3 $rel_target_script_2 > $hide_output
python $validator $rel_config_3 $abs_target_script_2 > $hide_output
python $validator $rel_config_3 $abs_target_script_1 > $hide_output

python $validator $abs_config_3 $rel_target_script_2 > $hide_output
python $validator $abs_config_3 $abs_target_script_2 > $hide_output
python $validator $abs_config_3 $abs_target_script_1 > $hide_output


Start-Sleep -Seconds 5


$m = @(Get-ChildItem -Path .\output -Filter '*.jsonl' -File -ErrorAction Stop | Where-Object { $_.Length -gt 0 })
echo "...... "
echo "...... "
echo "...... Found $($m.Count) non-empty .jsonl files in the .\test2\output directory."


$q = @(Get-ChildItem -Path ..\output -Filter '*.jsonl' -File -ErrorAction Stop | Where-Object { $_.Length -gt 0 })
echo "...... "
echo "...... "
echo "...... Found $($q.Count) non-empty .jsonl files in the root output directory."


$diff = ($m.Count-$n.Count)+($q.Count-$p.Count)

echo "...... "
echo "...... (   ($($m.Count) - $($n.Count))+($($q.Count) - $($p.Count))   )  ---> $diff"
echo "...... "
echo "...... "


if ( $diff -ne 21 ) {
    throw "Result:  Test failed, we should have extra 21 jsonl files in directory output and ..\output"
}
else {
    echo "Result:  Test passed"
}

