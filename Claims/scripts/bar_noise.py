"""How much of a calibration comes from assuming a measurement scatter?"""
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_ndtr
from bar_calibration import names, cases, save, load

def model(groups,sigma):
    # At 25,005 (relative 0), either adjacent bin is equally likely.
    # Scale the parameters by sigma for stable fits near the common boundary.
    def nll(p):
        k=p[0]
        total=0.
        for i,(x,y) in enumerate(groups):
            # y is +1 for high bin and -1 for low. In signed coordinates
            # the probability is P(0 < signed true level + noise < 10).
            u=y*(k*x+p[i+1])
            z=log_ndtr(u)
            a=log_ndtr(u-10/sigma)
            total-=np.sum(z+np.log(-np.expm1(np.minimum(-1e-15,a-z))))
        return total
    init=[0.]+[0.]*len(groups)
    opt=minimize(nll,init,bounds=[(0,None)]+[(None,None)]*len(groups),
                 method='L-BFGS-B',options={'ftol':1e-12,'gtol':1e-6})
    assert opt.success,opt.message
    return opt.fun,opt.x*sigma

def experiment():
    data=load('cal-integrals')
    out=[]
    for case in cases:
        for sigma in [.25,.5,1.,2.]:
            for pair in [[names[0]],[names[1]],names]:
                groups=[]
                for name in pair:
                    q=data[(data['video']==name)&(data['refresh']==1)]
                    groups.append((q[case]/100 if case!='time' else q[case]/10,np.sign(q['clean_ft']-25005)))
                loss,p=model(groups,sigma)
                gain=p[0]/(10 if case=='time' else 100)
                out.append(dict(model=case,sigma_ft=sigma,videos='+'.join(pair),gain=gain,
                       initial_G_ft=25005+p[1] if names[0] in pair else '',
                       initial_F_ft=25005+p[-1] if names[1] in pair else '',nll=loss))
    save('noise',out)
if __name__=='__main__':experiment()
