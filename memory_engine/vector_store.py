"""
VectorStore - 长效向量记忆模块
支持Chroma、FAISS和简单内存存储三种后端
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from config import Settings

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

try:
    import faiss
    import numpy as np
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False


class MemoryVectorStore:
    """简单的内存向量存储（作为默认回退）"""
    
    def __init__(self):
        self.texts: List[str] = []
        self.metadata: List[Dict] = []
    
    def _get_embedding(self, text: str) -> List[float]:
        """获取文本嵌入向量（简化版）"""
        import hashlib
        h = hashlib.md5(text.encode()).digest()
        return list(h[:128]) + [0.0] * (128 - len(h[:128]))
    
    def add_text(self, text: str, metadata: Optional[Dict] = None, collection_name: str = "default") -> str:
        """添加文本"""
        self.texts.append(text)
        self.metadata.append(metadata or {})
        return f"doc_{len(self.texts)}"
    
    def search(self, query: str, limit: int = 5, collection_name: str = "default") -> List[Dict]:
        """搜索相似文本"""
        query_embedding = self._get_embedding(query)
        
        results = []
        for i, text in enumerate(self.texts):
            text_embedding = self._get_embedding(text)
            # 简单的余弦相似度
            similarity = sum(a * b for a, b in zip(query_embedding, text_embedding))
            results.append({
                "text": text,
                "metadata": self.metadata[i],
                "distance": 1 - similarity  # 转换为距离
            })
        
        results.sort(key=lambda x: x["distance"])
        return results[:limit]
    
    def delete(self, doc_id: str, collection_name: str = "default") -> bool:
        """删除文档"""
        try:
            idx = int(doc_id.split("_")[1]) - 1
            if 0 <= idx < len(self.texts):
                del self.texts[idx]
                del self.metadata[idx]
                return True
            return False
        except:
            return False
    
    def get_collection_stats(self, collection_name: str = "default") -> Dict:
        """获取统计信息"""
        return {
            "collection": collection_name,
            "document_count": len(self.texts),
            "store_type": "memory"
        }
    
    def clear_collection(self, collection_name: str = "default") -> None:
        """清空集合"""
        self.texts.clear()
        self.metadata.clear()


class VectorStore:
    """向量存储引擎"""

    def __init__(
        self,
        store_type: Optional[str] = None,
        persist_path: Optional[Path] = None
    ):
        # 如果没有指定存储类型，选择第一个可用的
        if store_type is None:
            if CHROMA_AVAILABLE:
                self.store_type = "chroma"
            elif FAISS_AVAILABLE:
                self.store_type = "faiss"
            else:
                self.store_type = "memory"
        else:
            self.store_type = store_type
        
        self.persist_path = persist_path or (
            Settings.CHROMA_DB_PATH if self.store_type == "chroma" else Settings.FAISS_INDEX_PATH
        )

        if self.store_type == "chroma":
            if not CHROMA_AVAILABLE:
                raise ImportError("ChromaDB未安装，请运行: pip install chromadb")
            self._init_chroma()
        elif self.store_type == "faiss":
            if not FAISS_AVAILABLE:
                raise ImportError("FAISS未安装，请运行: pip install faiss-cpu")
            self._init_faiss()
        elif self.store_type == "memory":
            self._init_memory()
        else:
            raise ValueError(f"不支持的存储类型: {self.store_type}")

    def _init_chroma(self) -> None:
        """初始化ChromaDB"""
        self.persist_path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=str(self.persist_path),
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collections: Dict[str, Any] = {}

    def _init_faiss(self) -> None:
        """初始化FAISS"""
        self.persist_path.mkdir(parents=True, exist_ok=True)
        self.index = None
        self.texts: List[str] = []
        self.metadata: List[Dict] = []
    
    def _init_memory(self) -> None:
        """初始化内存存储"""
        self.memory_store = MemoryVectorStore()

    def _get_embedding(self, text: str) -> List[float]:
        """获取文本嵌入向量（简化版，实际应调用embedding模型）"""
        import hashlib
        h = hashlib.md5(text.encode()).digest()
        return list(h[:128]) + [0.0] * (128 - len(h[:128]))

    def _get_collection_chroma(self, collection_name: str):
        """获取或创建Chroma集合"""
        if collection_name not in self.collections:
            self.collections[collection_name] = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"description": f"Collection for {collection_name}"}
            )
        return self.collections[collection_name]

    def add_text(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        collection_name: str = "default"
    ) -> str:
        """添加文本到向量库"""
        metadata = metadata or {}

        if self.store_type == "chroma":
            collection = self._get_collection_chroma(collection_name)
            embedding = self._get_embedding(text)
            metadata["text"] = text[:100]

            collection.add(
                embeddings=[embedding],
                documents=[text],
                metadatas=[metadata],
                ids=[f"doc_{len(collection.get()['ids']) + 1}"]
            )
            return collection.get()["ids"][-1]

        elif self.store_type == "faiss":
            import numpy as np
            embedding = np.array([self._get_embedding(text)], dtype=np.float32)
            if self.index is None:
                dimension = len(embedding[0])
                self.index = faiss.IndexFlatL2(dimension)
                self.index.add(embedding)
            else:
                self.index.add(embedding)

            self.texts.append(text)
            self.metadata.append(metadata)

            self._save_faiss_index()
            return f"doc_{len(self.texts)}"
        
        elif self.store_type == "memory":
            return self.memory_store.add_text(text, metadata, collection_name)

    def search(
        self,
        query: str,
        limit: int = 5,
        collection_name: str = "default"
    ) -> List[Dict[str, Any]]:
        """搜索相似文本"""
        if self.store_type == "chroma":
            import numpy as np
            query_embedding = np.array([self._get_embedding(query)], dtype=np.float32)
            collection = self._get_collection_chroma(collection_name)
            results = collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=limit
            )

            search_results = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    search_results.append({
                        "text": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results["distances"] else 0
                    })
            return search_results

        elif self.store_type == "faiss":
            import numpy as np
            query_embedding = np.array([self._get_embedding(query)], dtype=np.float32)
            
            if self.index is None or self.index.ntotal == 0:
                return []

            distances, indices = self.index.search(query_embedding, min(limit, self.index.ntotal))

            search_results = []
            for i, idx in enumerate(indices[0]):
                if idx >= 0 and idx < len(self.texts):
                    search_results.append({
                        "text": self.texts[idx],
                        "metadata": self.metadata[idx],
                        "distance": float(distances[0][i])
                    })
            return search_results
        
        elif self.store_type == "memory":
            return self.memory_store.search(query, limit, collection_name)

    def delete(self, doc_id: str, collection_name: str = "default") -> bool:
        """删除文档"""
        if self.store_type == "chroma":
            collection = self._get_collection_chroma(collection_name)
            try:
                collection.delete(ids=[doc_id])
                return True
            except Exception:
                return False
        elif self.store_type == "faiss":
            idx_num = int(doc_id.split("_")[1]) - 1
            if 0 <= idx_num < len(self.texts):
                del self.texts[idx_num]
                del self.metadata[idx_num]
                self._rebuild_faiss_index()
                return True
            return False
        elif self.store_type == "memory":
            return self.memory_store.delete(doc_id, collection_name)

    def _save_faiss_index(self) -> None:
        """保存FAISS索引"""
        if self.index is not None:
            index_path = self.persist_path / "index.faiss"
            faiss.write_index(self.index, str(index_path))

            meta_path = self.persist_path / "metadata.json"
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump({
                    "texts": self.texts,
                    "metadata": self.metadata
                }, f, ensure_ascii=False)

    def _rebuild_faiss_index(self) -> None:
        """重建FAISS索引"""
        if not self.texts:
            self.index = None
            return

        import numpy as np
        embeddings = np.array([self._get_embedding(t) for t in self.texts], dtype=np.float32)
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        self._save_faiss_index()

    def get_collection_stats(self, collection_name: str = "default") -> Dict[str, Any]:
        """获取集合统计信息"""
        if self.store_type == "chroma":
            collection = self._get_collection_chroma(collection_name)
            count = len(collection.get()["ids"])
            return {
                "collection": collection_name,
                "document_count": count,
                "store_type": "chroma"
            }
        elif self.store_type == "faiss":
            return {
                "collection": collection_name,
                "document_count": len(self.texts),
                "store_type": "faiss"
            }
        elif self.store_type == "memory":
            return self.memory_store.get_collection_stats(collection_name)

    def clear_collection(self, collection_name: str = "default") -> None:
        """清空集合"""
        if self.store_type == "chroma":
            collection = self._get_collection_chroma(collection_name)
            collection.delete()
        elif self.store_type == "faiss":
            self.texts.clear()
            self.metadata.clear()
            self.index = None
        elif self.store_type == "memory":
            self.memory_store.clear_collection(collection_name)