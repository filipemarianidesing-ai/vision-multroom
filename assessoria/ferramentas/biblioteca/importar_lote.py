#!/usr/bin/env python3
"""
Importa para a base de referências os arquivos baixados de uma biblioteca compartilhada no Google Drive.

Entrada: um ou mais JSONs de resultado de download (lista de {id, caminho, titulo, mimeType, bytes, local, sha256, status}).
Para cada arquivo "ok":
  - PDF ou imagem → indexa (indexar.py, OCR quando necessário) com slug "bib-<fabricante>-<titulo>";
  - duplicata (mesmo SHA-256 de um já importado) → não indexa de novo; registra como duplicata;
  - ZIP/PPTX/vídeo/outros → só registra no catálogo da biblioteca.
Registra em fontes.json (origem = arquivo na pasta compartilhada, origem_sob_demanda=true), cria curadoria/<slug>.json
(só metadados) e indice/<slug>/conferencia.json (situação inicial "pendente"), e atualiza
referencias/biblioteca/catalogo-biblioteca.json (metadados públicos, sem conteúdo).

Uso: python3 assessoria/ferramentas/biblioteca/importar_lote.py --pasta-raiz-id ID --pasta-raiz-nome NOME resultado-lote-*.json
"""
import argparse, json, re, subprocess, sys, unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
APOST = RAIZ / "referencias" / "apostilas"
CAT = RAIZ / "referencias" / "biblioteca" / "catalogo-biblioteca.json"
INDEXAR = RAIZ / "ferramentas" / "apostila" / "indexar.py"
INDEXAVEL = {"application/pdf", "image/jpeg", "image/png", "text/plain"}


def slug(s, n=40):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n].strip("-")


def fabricante(caminho):
    partes = caminho.split("/")
    fab = partes[1] if len(partes) > 2 else partes[0]
    return re.sub(r"^\d+\.\s*", "", fab).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("resultados", nargs="+")
    ap.add_argument("--pasta-raiz-id", required=True)
    ap.add_argument("--pasta-raiz-nome", required=True)
    a = ap.parse_args()
    fontes = json.loads((APOST / "fontes.json").read_text(encoding="utf-8"))
    cat = json.loads(CAT.read_text(encoding="utf-8")) if CAT.exists() else {"_sobre": {}, "documentos": []}
    cat["_sobre"] = {"pasta": a.pasta_raiz_nome, "drive_folder_id": a.pasta_raiz_id,
                     "observacao": "Biblioteca de catálogos de fabricantes compartilhada com a Mariani por terceiro. "
                                   "Somente metadados aqui; conteúdo indexado fica fora do git (índice privado)."}
    por_sha = {d["sha256"]: d for d in cat["documentos"] if d.get("sha256")}
    por_id = {d["drive_file_id"]: d for d in cat["documentos"]}
    usados = {d.get("slug") for d in cat["documentos"]}
    novos = dup = idx = falha = 0
    for rf in a.resultados:
        for it in json.loads(Path(rf).read_text(encoding="utf-8")):
            if not str(it.get("status", "")).startswith("ok") or it["id"] in por_id:
                continue
            area = it["caminho"].split("/")[0]; fab = fabricante(it["caminho"])
            reg = {"drive_file_id": it["id"], "caminho": it["caminho"], "titulo": it["titulo"], "area": area,
                   "fabricante": fab, "mimeType": it["mimeType"], "bytes": it["bytes"], "sha256": it["sha256"]}
            if it["sha256"] in por_sha:
                reg["duplicata_de"] = por_sha[it["sha256"]].get("slug") or por_sha[it["sha256"]]["drive_file_id"]
                reg["situacao"] = "duplicata (não indexada)"; dup += 1
            elif it["mimeType"] in INDEXAVEL:
                base = f"bib-{slug(fab, 18)}-{slug(Path(it['titulo']).stem)}"
                s, k = base, 2
                while s in usados or s in fontes:
                    s = f"{base}-{k}"; k += 1
                r = subprocess.run([sys.executable, "-I", str(INDEXAR), it["local"], "--slug", s,
                                    "--titulo", it["titulo"], "--autor", f"{fab} (fabricante)",
                                    "--edicao", "não informada — conforme documento"], capture_output=True, text=True)
                if r.returncode != 0:
                    reg["situacao"] = "erro na indexação: " + (r.stderr.strip().splitlines() or ["?"])[-1][:200]; falha += 1
                else:
                    out = json.loads(r.stdout)
                    orig = next((APOST / "originais" / s).glob("*"))
                    fontes[s] = {"descricao": f"{fab} — {it['titulo']} ({area})",
                                 "armazenamento": f"Pasta compartilhada '{a.pasta_raiz_nome}' (proprietário terceiro) — original sob demanda",
                                 "origem_sob_demanda": True,
                                 "origem": {"titulo": orig.name, "drive_file_id": it["id"], "sha256": it["sha256"], "bytes": it["bytes"]},
                                 "backup": None}
                    (APOST / "curadoria" / f"{s}.json").write_text(json.dumps({"metadados": {"titulo": it["titulo"],
                        "autor": f"{fab} (fabricante)", "edicao": "não informada — conforme documento"},
                        "paginas_impressas": {}, "notas": f"Importado de '{a.pasta_raiz_nome}/{it['caminho']}'."},
                        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    (APOST / "indice" / s / "conferencia.json").write_text(json.dumps({"documento": s, "itens": [{
                        "id": "doc-geral", "posicao": 1, "pagina_impressa": None, "tipo": "unidade/conceito",
                        "transcricao_fiel": "Catálogo/ficha de fabricante indexado automaticamente",
                        "correcao_proposta": None, "justificativa": None, "fonte_da_correcao": None, "situacao": "pendente",
                        "conferido_por": None, "data": None, "revisao_independente": None,
                        "observacao": "Dados técnicos ainda não conferidos na imagem; conferir antes de usar em cálculo."}]},
                        ensure_ascii=False, indent=2), encoding="utf-8")
                    reg.update({"slug": s, "paginas": out["paginas"], "leitura": out["metodos"],
                                "avisos": out["avisos"], "situacao": "indexado"})
                    usados.add(s); idx += 1
                    print(f"  {s}: {out['paginas']} pp {out['metodos']}", file=sys.stderr)
            else:
                reg["situacao"] = "registrado (formato não indexável)"
            cat["documentos"].append(reg); por_id[it["id"]] = reg; novos += 1
            if it["sha256"] not in por_sha:
                por_sha[it["sha256"]] = reg
            (APOST / "fontes.json").write_text(json.dumps(fontes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            CAT.parent.mkdir(parents=True, exist_ok=True)
            CAT.write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"novos": novos, "indexados": idx, "duplicatas": dup, "falhas": falha}, ensure_ascii=False))


if __name__ == "__main__":
    main()
