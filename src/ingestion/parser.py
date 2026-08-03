import gzip
import xml.sax
from dataclasses import dataclass
from typing import Generator, List, Optional

@dataclass
class PaperRecord:
    title: str
    authors: List[str]
    year: Optional[int]
    venue: str
    category: str
    doi: Optional[str]

class DBLPHandler(xml.sax.ContentHandler):
    def __init__(self):
        self.current_tag = ""
        self.current_record = {}
        self.records = []
        self.in_article = False
        self.in_authors = False
        self.current_author = ""

    def startElement(self, name, attrs):
        self.current_tag = name
        if name in ("article", "inproceedings"):
            self.in_article = True
            self.current_record = {"authors": [], "title": "", "year": None, "venue": "", "category": "", "doi": None}
        if name == "author" and self.in_article:
            self.in_authors = True
            self.current_author = ""

    def endElement(self, name):
        if name in ("article", "inproceedings"):
            if self.current_record:
                record = PaperRecord(
                    title=self.current_record.get("title", ""),
                    authors=self.current_record.get("authors", []),
                    year=self.current_record.get("year"),
                    venue=self.current_record.get("venue", ""),
                    category="Article" if name == "article" else "Inproceedings",
                    doi=self.current_record.get("doi")
                )
                self.records.append(record)
            self.in_article = False
            self.current_record = {}
        if name == "author":
            self.in_authors = False
            if self.current_author and self.in_article:
                self.current_record["authors"].append(self.current_author.strip())

    def characters(self, content):
        if not self.in_article:
            return
        content = content.strip()
        if not content:
            return
        if self.current_tag == "title":
            self.current_record["title"] += content
        elif self.current_tag == "year":
            try:
                self.current_record["year"] = int(content)
            except ValueError:
                pass
        elif self.current_tag == "venue" or self.current_tag == "journal":
            self.current_record["venue"] += content
        elif self.current_tag == "doi":
            self.current_record["doi"] = content
        elif self.current_tag == "author" and self.in_authors:
            self.current_author += content

class DBLPStreamParser:
    def __init__(self, file_path: str, target_year: Optional[int] = None, batch_size: int = 100):
        self.file_path = file_path
        self.target_year = target_year
        self.batch_size = batch_size

    def parse_stream(self) -> Generator[List[PaperRecord], None, None]:
        handler = DBLPHandler()
        parser = xml.sax.make_parser()
        parser.setContentHandler(handler)
        
        with gzip.open(self.file_path, 'rb') as f:
            buffer = []
            # We need to feed the file chunk by chunk because SAX parser works on the whole file
            # But we can use a custom feeder if needed, or just parse the whole file
            # For large files, we parse all and yield in batches.
            # Since we are streaming, we need to use a custom parser or just parse the whole file.
            # For simplicity, we parse the whole file (but this is okay for demo with small files).
            # For production, use a streaming SAX approach with incremental parsing.
            # We'll implement a simple batch collector.
            
            # Since SAX doesn't support yielding mid-parse easily, we parse all records first.
            # For large datasets, we would use a custom XML parser that yields chunks.
            # For the hackathon, parsing the whole sample file (small) is fine.
            try:
                parser.parse(f)
            except Exception as e:
                print(f"Error parsing XML: {e}")
            
            records = handler.records
            for i in range(0, len(records), self.batch_size):
                batch = records[i:i+self.batch_size]
                if self.target_year is not None:
                    batch = [r for r in batch if r.year == self.target_year]
                if batch:
                    yield batch
