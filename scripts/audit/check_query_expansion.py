"""Compare offline source retrieval for descriptive Vietnamese questions."""
import argparse
import json
from pathlib import Path

from src.core.common import ROOT, VERSIONS, DataError, load_config, write_json
from src.retrieval.document_index import load_document_index
from src.retrieval.embedding import SentenceEmbedder
from src.retrieval.query_terms import QUERY_EXPANSION_CONFIG, VI_API_HINTS, VI_TECHNICAL_TERMS
from src.retrieval.retrieve import Retriever
from src.core.version_policy import eligible


# Development examples exercise these cues, including an exploratory example
# outside the cue list. A hit means a source from the expected API section.
CASES = (
    ("Hàm nào kiểm tra biểu thức chính quy có khớp toàn bộ chuỗi không?", ("re.fullmatch",)),
    ("Cách tìm phần đầu tiên trong chuỗi khớp với biểu thức chính quy?", ("re.search",)),
    ("Cần biểu thức chính quy khớp một đoạn bất kỳ, không cần khớp toàn bộ chuỗi?", ("re.search",)),
    ("Giải tuần tự chuỗi JSON thành đối tượng Python bằng hàm nào?", ("json.loads",)),
    ("Hàm nào phân tích cú pháp một chuỗi TOML thành từ điển?", ("tomllib.loads",)),
    ("Cách chuyển lớp dữ liệu thành từ điển và sao chép sâu các đối tượng lồng nhau?", ("dataclasses.asdict",)),
    ("Hàm nào sao chép tệp và giữ siêu dữ liệu?", ("shutil.copy2",)),
    ("Bộ nhớ đệm bỏ mục ít dùng gần đây nhất, các đối số phải băm được không?", ("functools.lru_cache",)),
    ("Vị trí chèn vào danh sách đã sắp xếp nằm bên trái các phần tử trùng nhau dùng hàm nào?", ("bisect.bisect_left",)),
    ("Vị trí chèn vào danh sách đã sắp xếp nằm bên phải các phần tử trùng nhau dùng hàm nào?", ("bisect.bisect_right",)),
    ("Kiểm tra hai số có gần bằng nhau theo sai số tương đối và sai số tuyệt đối ra sao?", ("math.isclose",)),
    ("Cách lấy mẫu ngẫu nhiên không hoàn lại từ một dãy?", ("random.sample",)),
    ("Cách lấy mẫu ngẫu nhiên có hoàn lại từ một dãy?", ("random.choices",)),
    ("Hàm nào xáo trộn danh sách tại chỗ?", ("random.shuffle",)),
    ("Hàm nào biến danh sách thành cấu trúc đống tại chỗ trong thời gian tuyến tính?", ("heapq.heapify",)),
    ("Trình quản lý ngữ cảnh nào cho phép bỏ qua ngoại lệ và chạy tiếp sau khối with?", ("contextlib.suppress",)),
    ("Hàm nào chờ tác vụ bất đồng bộ và hủy tác vụ khi hết thời gian?", ("asyncio.wait_for",)),
    ("Hàm nào tính trung bình cộng của một dãy số?", ("statistics.mean",)),
    ("Cách tách URL thành các phần, kể cả tham số đường dẫn?", ("urllib.parse.urlparse",)),
    ("Cách tách URL mà không tách riêng tham số đường dẫn?", ("urllib.parse.urlsplit",)),
    ("Cách kiểm tra đường dẫn có phải liên kết tượng trưng?", ("pathlib.Path.is_symlink", "os.path.islink")),
    ("Làm sao chuyển dữ liệu nhị phân sang chuỗi thập lục phân?", ("binascii.hexlify", "bytes.hex")),
)
NAMED_CONTROLS = ("re.fullmatch kiểm tra khớp toàn bộ chuỗi ra sao?", "random.sample lấy mẫu không hoàn lại ra sao?")


def measure():
    config = load_config()
    index = load_document_index(ROOT)
    embedder = SentenceEmbedder(config)
    cases = CASES + tuple((question, ()) for question in NAMED_CONTROLS)
    rows = [{"question": question, "target_apis": symbols, "version": version, "variants": {}}
            for question, symbols in cases for version in VERSIONS]
    summaries = {}
    for variant in (VI_TECHNICAL_TERMS, VI_API_HINTS):
        searcher = Retriever.load(ROOT, embedder, {**config, QUERY_EXPANSION_CONFIG: variant},
                                  get_document_index=lambda: index)
        for row in rows:
            version = row["version"]
            evidence = searcher.search(row["question"], [version], "B")
            if any(not eligible(chunk, version) for chunk in evidence):
                raise DataError(f"Nguồn sai phiên bản cho câu {row['question']}")
            targets = {index.chunks[i]["chunk_id"] for symbol in row["target_apis"]
                       for i in index.api_sections.get(symbol, ())
                       if index.chunks[i]["source_version"] == version
                       and not index.chunks[i].get("atomic_version_note")
                       and index.chunks[i]["evidence_role"] == "ordinary"}
            rank = next((i for i, chunk in enumerate(evidence, 1) if chunk["chunk_id"] in targets), None)
            row["target_available"] = bool(targets)
            row["variants"][variant] = {"target_rank": rank,
                                       "source_ids": [chunk["chunk_id"] for chunk in evidence],
                                       "source_urls": [chunk["url"] for chunk in evidence]}
        eligible_rows = [row["variants"][variant] for row in rows if row["target_available"]]
        summaries[variant] = {"hit_at_1": sum(item["target_rank"] == 1 for item in eligible_rows),
                              "hit_in_context": sum(item["target_rank"] is not None for item in eligible_rows),
                              "cases_with_target": len(eligible_rows)}
    named = [row for row in rows if not row["target_apis"]]
    unchanged = sum(row["variants"][VI_TECHNICAL_TERMS] == row["variants"][VI_API_HINTS] for row in named)
    return {"kind": "development_retrieval_check", "corpus_version": searcher.corpus_version,
            "embedding": embedder.identity, "summary": summaries,
            "named_controls": {"unchanged": unchanged, "total": len(named)},
            "cases_without_target_source": sum(bool(row["target_apis"]) and not row["target_available"] for row in rows),
            "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Ghi kết quả và nguồn của từng câu ra JSON.")
    args = parser.parse_args()
    result = measure()
    if args.out:
        write_json(args.out, result)
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
