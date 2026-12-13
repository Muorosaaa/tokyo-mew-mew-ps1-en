def menu(i):
    # Special has a full-width battle help box. 280 px fits on screen.
    if i==61: return 35
    for a,b,w in ((1,4,15.5),(8,15,11.6),(22,23,8.7),(24,25,5.8),(30,48,33),(48,64,33.3),(64,92,31.9),(92,132,13.05),(132,162,15.5),(176,178,23.2),(178,215,15.5),(244,256,31.9)):
        if a<=i<b: return w
    return None
def items(i): return 11.6 if i<118 else 36.25
def skilldesc(i): return 10.15 if i<32 else 36.25
