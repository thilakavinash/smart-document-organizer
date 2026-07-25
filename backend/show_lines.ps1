$lines = Get-Content app\ai_engine\classification\classifier.py
$lines[29..69] | ForEach-Object { $i++; "$i`: $_" }
