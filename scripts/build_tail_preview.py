"""Generate a standard-normal critical-region diagram at alpha=0.05."""
from pathlib import Path
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"assets/tail-regions.png")
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    x=np.linspace(-4,4,1601)
    y=norm.pdf(x)
    alpha=.05
    a=norm.ppf(alpha)
    b=norm.ppf(1-alpha)
    two=norm.ppf(1-alpha/2)
    cases=[
        ("Left-tailed",x<=a,[a],"H1: μ < μ₀", "5%"),
        ("Two-tailed",np.abs(x)>=two,[-two,two],"H1: μ ≠ μ₀","2.5% each"),
        ("Right-tailed",x>=b,[b],"H1: μ > μ₀","5%"),
    ]
    fig,axes=plt.subplots(1,3,figsize=(12.8,4.1))
    fig.patch.set_facecolor("#F3F7FA")
    fig.text(.06,.92,"Choose the alternative before calculating p",fontsize=19,weight="bold",color="#183344")
    fig.text(.06,.85,"Standard normal null distribution | Critical rejection regions, α = 0.05",fontsize=11,color="#516775")
    for ax,(title,mask,critical,alt,area) in zip(axes,cases):
        ax.set_facecolor("white")
        ax.plot(x,y,color="#176B87",linewidth=2)
        ax.fill_between(x,0,y,where=mask,color="#CD7B24",alpha=.85,interpolate=True)
        for value in critical:
            ax.axvline(value,color="#CD7B24",linestyle="--",linewidth=1)
            ax.text(value,.34,f"{value:.3f}",ha="center",va="bottom",fontsize=9,color="#9A4E12")
        ax.set_title(f"{title}  •  {alt}",fontsize=11,weight="bold",loc="left",color="#183344")
        ax.text(.5,.9,f"Rejected area: {area}",transform=ax.transAxes,ha="center",fontsize=9,color="#516775")
        ax.set(xlim=(-4,4),ylim=(0,.49),xlabel="z statistic",xticks=[-4,-2,0,2,4])
        ax.set_yticks([])
        for side in ["top","right","left"]:ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("#A6B5BE")
    fig.subplots_adjust(left=.06,right=.96,bottom=.18,top=.72,wspace=.26)
    fig.text(.06,.035,"Shaded regions are fixed by α under H0; the p-value instead depends on the observed statistic.",fontsize=9,color="#516775")
    fig.savefig(args.output,dpi=140,facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__=="__main__":
    main()
