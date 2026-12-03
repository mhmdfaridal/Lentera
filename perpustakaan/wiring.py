from .services import (
    DjangoPembacaBuku,
    DjangoPembacaJurnal,
    DjangoPeminjamBuku,
    PembacaBuku,
    PembacaJurnal,
    PeminjamBuku,
)

peminjam_buku: PeminjamBuku = DjangoPeminjamBuku()
pembaca_buku: PembacaBuku = DjangoPembacaBuku()
pembaca_jurnal: PembacaJurnal = DjangoPembacaJurnal()
