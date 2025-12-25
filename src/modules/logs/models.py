from pydantic import BaseModel, Field


class LogChunk(BaseModel):
    """Represents a chunk of logs for parallel processing"""

    chunk_index: int
    total_chunks: int
    chunk_size: int
    start_timestamp: str | None = None
    end_timestamp: str | None = None
    logs: list[dict]

    def get_time_range_description(self) -> str:
        """Human-readable time range for this chunk"""
        if self.start_timestamp and self.end_timestamp:
            return f"{self.start_timestamp} to {self.end_timestamp}"
        return f"Chunk {self.chunk_index + 1} of {self.total_chunks}"


class ChunkAnalysisResult(BaseModel):
    """Result from a single worker agent analyzing a chunk"""

    chunk_index: int
    chunk_time_range: str
    chunk_size: int
    analysis: str
    success: bool
    error_message: str | None = None
    processing_time_seconds: float


class ConsolidatedAnalysis(BaseModel):
    """Final result from coordinator agent"""

    answer: str
    total_records_analyzed: int
    chunks_processed: int
    chunks_failed: int
    total_processing_time_seconds: float
