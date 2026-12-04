#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
catalogo="$repo_dir/material/catalogo.tsv"
salida="$repo_dir/material/extraido"

command -v pdftotext >/dev/null || {
    echo "Error: falta pdftotext (paquete poppler-utils)." >&2
    exit 1
}

mkdir -p "$salida"

# Los .docx no tienen paginación estable al convertirlos, así que se extraen con
# marcas de sección en lugar de marcas de página. Se citan como [ID, Unidad N].
tail -n +2 "$catalogo" | while IFS=$'\t' read -r id tipo titulo ruta paginas ciclo estado original; do
    [[ "$ruta" == *.docx ]] || continue
    docx="$repo_dir/$ruta"
    destino="$salida/$id.txt"

    if [[ ! -f "$docx" ]]; then
        echo "Error: no existe $ruta (fuente $id)." >&2
        exit 1
    fi

    command -v pandoc >/dev/null || {
        echo "Error: falta pandoc para extraer $id ($ruta)." >&2
        exit 1
    }

    {
        echo "FUENTE: $id"
        echo "TITULO: $titulo"
        echo "ORIGINAL: $ruta"
        echo
        pandoc -f docx -t plain --wrap=none "$docx"
    } > "$destino"
    echo "Extraída $id -> material/extraido/$id.txt"
done

tail -n +2 "$catalogo" | while IFS=$'\t' read -r id tipo titulo ruta paginas ciclo estado original; do
    [[ "$ruta" == *.pdf ]] || continue
    pdf="$repo_dir/$ruta"
    destino="$salida/$id.txt"
    temporal="$(mktemp)"

    if [[ ! -f "$pdf" && "$estado" == "local" ]]; then
        echo "Omitida $id: fuente local no versionada ausente en esta copia."
        rm -f "$temporal"
        continue
    fi

    if [[ ! -f "$pdf" ]]; then
        echo "Error: no existe $ruta (fuente $id)." >&2
        rm -f "$temporal"
        exit 1
    fi

    pdftotext -layout "$pdf" "$temporal"
    awk -v id="$id" -v titulo="$titulo" -v ruta="$ruta" '
        BEGIN {
            RS="\f"
            print "FUENTE: " id
            print "TITULO: " titulo
            print "ORIGINAL: " ruta
        }
        {
            sub(/[[:space:]]+$/, "", $0)
            print "\n===== PAGINA " NR " =====\n"
            print $0
        }
    ' "$temporal" > "$destino"
    rm -f "$temporal"
    echo "Extraída $id -> material/extraido/$id.txt"
done
