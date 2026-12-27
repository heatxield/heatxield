import os,sys,json,csv,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0,os.path.join(ROOT,'model'))
DATA=os.path.join(ROOT,'data'); FIG=os.path.join(ROOT,'figures'); OUT=os.path.join(ROOT,'outputs')
os.makedirs(FIG,exist_ok=True); os.makedirs(OUT,exist_ok=True)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':8,'axes.linewidth':0.6})
def read_csv(name):
    with open(os.path.join(DATA,name)) as fh: return list(csv.DictReader(fh))
def read_json(name):
    with open(os.path.join(DATA,name)) as fh: return json.load(fh)
