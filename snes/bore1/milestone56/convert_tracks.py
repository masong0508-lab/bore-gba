#!/usr/bin/env python3
"""Extend the verified M55 converter without modifying its AIM search."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'milestone55'))
import convert_music as prior
prior.NEW={**prior.NEW,'cynicaller_dnb':'THE CYNICAL SYNDICATION','hotdamn_rave':'HOT DAMN'}
if __name__=='__main__':prior.main()
