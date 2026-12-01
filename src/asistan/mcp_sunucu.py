"""Uzman sistemi (dolandırıcılık risk skorlama) MCP sunucusu olarak yayınlar ve istemci tarafını içerir (Hafta 5).
MCP (Model Context Protocol): bir aracı "standart bir fişle" sunmanın yolu. Aynı sunucuya bu asistan da,
başka bir ekibin asistanı da, Claude Desktop gibi hazır bir uygulama da bağlanabilir; aracı her biri için
yeniden yazmak gerekmez. Araç yine aynı: araclar.py'deki risk_skoru (mock API'deki uzman sistemi çağırır).

Güvenlik kararı Hafta 2 ile aynı: müşteri numarası aracın parametresi DEĞİLDİR. Sunucu başlatılırken
AKTIF_MUSTERI ortam değişkeniyle verilir; model başka bir müşterinin skorunu isteyemez.

Sunucuyu tek başına başlatma (MCP Inspector vb. için):  AKTIF_MUSTERI=M0031 python -m asistan.mcp_sunucu
Ajanın risk_skoru'nu MCP üzerinden kullanması:  .env'de RISK_SKORU_MCP=1
"""

import asyncio
import logging
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Annotated

from langchain_core.tools import StructuredTool
from mcp.server.fastmcp import FastMCP
from pydantic import Field

from asistan import araclar
from asistan.ayarlar import PROJE_KOKU

# ---------------------------------------------------------------------------
# SUNUCU: sadece uzman sistemin OKUMA araçları. Açıklamalar araclar.py'den gelir (tek yerde yazılı).
# ---------------------------------------------------------------------------

mcp = FastMCP("ornek-bank-risk-skorlama", log_level="WARNING")


@mcp.tool(description=araclar.risk_skoru.description)
def risk_skoru(islem_id: Annotated[str, Field(description="Kart işleminin (I...) ya da EFT'nin (E...) numarası")]) -> str:
    with araclar.musteri_oturumu(os.environ["AKTIF_MUSTERI"]):  # müşteri sunucunun; istemci değiştiremez
        try:
            return araclar.risk_skoru.invoke({"islem_id": islem_id})
        except araclar.ApiHatasi as e:
            return f"HATA: {e}"


@mcp.tool(description="Risk skorlama sisteminin kurallarını (hangi durum kaç puan) döner. Müşteriye özel değildir.")
def risk_kurallari() -> str:
    return araclar.api_cagir("GET", "/risk_kurallari")["kurallar"]


# ---------------------------------------------------------------------------
# İSTEMCİ (ajan tarafı)
# ---------------------------------------------------------------------------

def senkron_calistir(coro):
    """Asenkron bir işi bekleyip sonucunu döner. Jupyter'de zaten çalışan bir olay döngüsü olduğu için
    asyncio.run() orada hata verir; o durumda işi ayrı bir iş parçacığında çalıştırırız."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:  # döngü yok (terminal, eval): doğrudan
        return asyncio.run(coro)
    with ThreadPoolExecutor(max_workers=1) as havuz:
        return havuz.submit(asyncio.run, coro).result()


def mcp_araclarini_yukle(musteri_no: str) -> dict:
    """MCP sunucusunu alt süreç olarak başlatır, araçlarını LangChain aracı olarak döner: {ad: araç}.

    langchain-mcp-adapters araçları asenkrondur; ajanımız senkron çalıştığı için her aracı senkron_calistir ile
    saran küçük bir senkron araca çeviriyoruz. Her çağrı yeni bir MCP oturumu (yeni alt süreç) açar: yavaş
    ama basit ve anlaşılır."""
    from langchain_mcp_adapters.client import MultiServerMCPClient

    istemci = MultiServerMCPClient({
        "risk": {
            "transport": "stdio",
            "command": sys.executable,
            "args": ["-m", "asistan.mcp_sunucu"],
            "cwd": str(PROJE_KOKU),
            # Sadece gereken değişkenler: API anahtarı gibi sırlar araç sunucusuna geçmez.
            "env": {"AKTIF_MUSTERI": musteri_no, "PYTHONPATH": str(PROJE_KOKU / "src"),
                    "MOCK_API_URL": os.getenv("MOCK_API_URL", ""), "NO_PROXY": os.getenv("NO_PROXY", "")},
        }
    })
    asenkron_araclar = senkron_calistir(istemci.get_tools())

    def senkron_yap(arac):
        def calistir(**parametreler) -> str:
            sonuc = senkron_calistir(arac.ainvoke(parametreler))
            # Adaptör metni [{"type": "text", "text": ...}] listesi olarak dönebilir; düz metne çeviriyoruz
            if isinstance(sonuc, list):
                sonuc = "\n".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in sonuc)
            return sonuc
        return StructuredTool.from_function(func=calistir, name=arac.name, description=arac.description,
                                            args_schema=arac.args_schema)

    return {a.name: senkron_yap(a) for a in asenkron_araclar}


if __name__ == "__main__":
    if not os.environ.get("AKTIF_MUSTERI"):
        sys.exit("AKTIF_MUSTERI ortam değişkeni gerekli (ör. AKTIF_MUSTERI=M0031).")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # her HTTP isteğini stderr'e basmasın
    mcp.run(transport="stdio")
