class TextChunker:
    def __init__(self, chunk_size: int = 500, overlap: int = 100):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be smaller than chunk_size")

        self.chunk_size = chunk_size
        self.overlap = overlap

    def split_text(self, text: str) -> list[str]:
        words = text.split()
        chunks = []

        start = 0

        while start < len(words):
            end = start + self.chunk_size
            chunk = " ".join(words[start:end])

            if chunk:
                chunks.append(chunk)

            start += self.chunk_size - self.overlap

        return chunks