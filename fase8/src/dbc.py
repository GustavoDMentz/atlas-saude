"""Leitor rápido de .dbc do DATASUS: descomprime em disco (HD) e mapeia colunas de largura fixa com numpy. Apaga só o próprio temporário."""
import datasus_dbc, numpy as np, struct, pathlib, os, pandas as pd
TMP = pathlib.Path("/mnt/dados_linux/tmp"); 
def ler(p, cols):
    d = TMP/f"atlas8_{os.getpid()}_{pathlib.Path(p).stem}.dbf"; datasus_dbc.decompress(str(p), str(d))
    try:
        h = open(d, "rb").read(32); n, hl, rl = struct.unpack("<IHH", h[4:12]); f = open(d, "rb").read(hl)[32:]; dt = [("_d","S1")]; i = 0
        while i+32 <= len(f) and f[i] != 0x0D: dt.append((f[i:i+11].split(b"\0")[0].decode("latin1"), f"S{f[i+16]}")); i += 32
        m = np.memmap(d, dtype=np.dtype(dt), mode="r", offset=hl, shape=(n,)); return pd.DataFrame({c: np.array(m[c]) for c in cols if c in m.dtype.names})
    finally: d.unlink(missing_ok=True)
