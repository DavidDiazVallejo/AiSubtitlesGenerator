# Create virtual environment
## Option 1: Using venv (built-in, standard way)

1. Open a terminal in your project folder.
2. Create virtual environment: ```python -m venv env```
3. Activate environment: ```env\Scripts\activate```
4. Once activated, your terminal prompt will change, showing something like:'(env) C:\Users\you\project>'
5. Install packages inside this environment: ```pip install numpy pandas```
6. Deactivate the environment when done: ```deactivate```

## Option 2: Using conda (if you use Anaconda or Miniconda)
* Create environment with Conda
```bash
conda create --name myenv python=3.11
conda activate myenv
```
* Install packages as normal
```bash
pip install torch whisper
```

# Create a requirements.txt automatically
```bash
pip freeze > requirements.txt
```

# Installing packages

Run:
```bash
pip install -r requirements.txt
```

# Checking where python is installed
```bash
python

>>> import os, sys
>>> os.path.dirname(sys.executable)
```

# Installing pytorch and Cuda

We need to do it when running python 3.10. The 3.13 version doesn't have compatible cuda versions

## 🧩 Step 1: Uninstall current CPU build
```bash
pip uninstall torch torchvision torchaudio -y
```

## 🧩 Step 2: Reinstall from PyTorch’s CUDA 12.1 index
Make sure the it is the same version as the CUDA toolkit installed in your system
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
```
⚠️ Do not use requirements.txt for this line — do it manually first.
import torch
print(torch.__version__)
print(torch.cuda.is_available())

we should see:   
2.5.1+cu121   
True   

## 🧩 Step 3: Update your requirements.txt (optional)   
torch==2.5.1+cu121   
torchvision==0.20.1+cu121   
torchaudio==2.5.1+cu121   
--extra-index-url https://download.pytorch.org/whl/cu121   

## 🧩 Step 4: Verify your GPU works
import torch   
print("🔥 CUDA available?", torch.cuda.is_available())   
if torch.cuda.is_available():   
    print("Device:", torch.cuda.get_device_name(0))   

## Command example
 python AiSubtitleGenerator.py --input "D:\Users\david\Videos\YoSoyTuEn2020.mp4" --output "YoDelFuturo3.srt" --model medium --device gpu
 
 python AiSubtitleGenerator.py --input "D:\Users\david\Downloads\eMule\Incoming\Perfectos Desconocidos.avi" --output "Perfectos_Desconocidos_es.srt" --model medium --device gpu --language es --keepaudio True