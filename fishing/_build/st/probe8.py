import os,subprocess
H=os.path.dirname(os.path.abspath(__file__)); W=os.environ['RUNNER_TEMP']+'/pw'; os.makedirs(W,exist_ok=True)
subprocess.run('npm i --silent playwright-core@1.48.0',shell=True,cwd=W); subprocess.run(['node',H+'/probe8.js'],env={**os.environ,'NODE_PATH':W+'/node_modules'})
