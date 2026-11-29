"""Run all M31 suites against the M32 build, plus independent residence checks."""
import verify_m31 as v,build_milestone32 as m
v.m=m
for k in ('world','RADDRS','RLENS','RDEST'):setattr(m,k,getattr(m.m31,k))
if __name__=='__main__':v.main()
