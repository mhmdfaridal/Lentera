import json
from dataclasses import dataclass
from typing import Protocol
from urllib.parse import urlparse

from django.conf import settings
from django.http import Http404
from django.shortcuts import get_object_or_404

from .models import BukuDigital, CustomUser, Jurnal, Peminjaman


class PeminjamBuku(Protocol):
    def sudah_dipinjam(self, user: CustomUser, id_item: str) -> bool: ...

    def batas_penuh(self, user: CustomUser) -> bool: ...

    def catat(self, user: CustomUser, buku: BukuDigital) -> Peminjaman: ...


class PembacaBuku(Protocol):
    def peminjaman_aktif(
        self, user: CustomUser, buku: BukuDigital
    ) -> Peminjaman | None: ...

class PembacaJurnal(Protocol):
    def ambil_data(self, jurnal_id: str) -> DataPembacaanJurnal: ...

@dataclass(frozen=True)
class DataPembacaanJurnal:
    judul: str
    penulis: str
    reader_url: str
    sumber_url: str
    is_pdf: bool


class DjangoPeminjamBuku:
    def sudah_dipinjam(self, user: CustomUser, id_item: str) -> bool:
        return Peminjaman.objects.filter(
            user=user,
            buku_digital_id=id_item,
            status='Dibaca',
        ).exists()

    def batas_penuh(self, user: CustomUser) -> bool:
        jumlah_aktif = Peminjaman.objects.filter(
            user=user,
            status='Dibaca',
        ).count()
        return jumlah_aktif >= user.max_loans

    def catat(self, user: CustomUser, buku: BukuDigital) -> Peminjaman:
        return Peminjaman.objects.create(user=user, buku_digital=buku)


class DjangoPembacaBuku:
    def peminjaman_aktif(
        self, user: CustomUser, buku: BukuDigital
    ) -> Peminjaman | None:
        return Peminjaman.objects.filter(
            user=user,
            buku_digital=buku,
            status='Dibaca',
        ).first()


class DjangoPembacaJurnal:
    def ambil_data(self, jurnal_id: str) -> DataPembacaanJurnal:
        if jurnal_id.startswith('JSON-'):
            try:
                index = int(jurnal_id[5:])
                with (settings.BASE_DIR / 'jurnal_teknik.json').open(
                    encoding='utf-8'
                ) as file:
                    semua_jurnal = json.load(file)
                if index < 0:
                    raise IndexError
                jurnal = semua_jurnal[index]
            except (ValueError, IndexError, OSError, json.JSONDecodeError):
                raise Http404('Jurnal tidak ditemukan')

            judul = jurnal.get('judul', 'Tanpa judul')
            penulis = jurnal.get('penulis', 'Penulis tidak diketahui')
            reader_url = jurnal.get('pdf_url') or ''
            sumber_url = jurnal.get('doi_url') or jurnal.get('sumber_url') or ''
        else:
            jurnal = get_object_or_404(Jurnal, pk=jurnal_id)
            judul = jurnal.judul
            penulis = jurnal.penulis
            reader_url = jurnal.link_akses or ''
            sumber_url = ''
            try:
                with (settings.BASE_DIR / 'jurnal_teknik.json').open(
                    encoding='utf-8'
                ) as file:
                    semua_jurnal = json.load(file)
                sumber_url = next(
                    (
                        item.get('doi_url') or item.get('sumber_url', '')
                        for item in semua_jurnal
                        if item.get('judul', '').casefold() == judul.casefold()
                    ),
                    '',
                )
            except (OSError, json.JSONDecodeError):
                pass
            if not sumber_url and not urlparse(reader_url).path.lower().endswith('.pdf'):
                sumber_url = reader_url

        return DataPembacaanJurnal(
            judul=judul,
            penulis=penulis,
            reader_url=reader_url,
            sumber_url=sumber_url,
            is_pdf=urlparse(reader_url).path.lower().endswith('.pdf'),
        )
