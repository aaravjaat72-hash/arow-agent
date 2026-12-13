# CPU-only inference image for a small Qwen GGUF model.
# Build is performed once by the container host; model weights are downloaded at runtime.
FROM ubuntu:24.04 AS llama-build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake git libgomp1 ca-certificates && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /src
RUN git clone --depth 1 https://github.com/ggml-org/llama.cpp.git
WORKDIR /src/llama.cpp
RUN cmake -B build -DGGML_NATIVE=OFF -DGGML_OPENMP=ON -DLLAMA_BUILD_SERVER=ON -DCMAKE_BUILD_TYPE=Release && \
    cmake --build build --config Release --target llama-server -j2

FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates python3 python3-pip && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=llama-build /src/llama.cpp/build/bin/llama-server /usr/local/bin/llama-server
COPY download_model.py start.sh ./
RUN chmod +x /app/start.sh
ENV MODEL_REPO_ID=bartowski/Qwen2.5-3B-Instruct-GGUF
ENV MODEL_FILE=Qwen2.5-3B-Instruct-Q4_K_M.gguf
ENV MODEL_PATH=/data/model.gguf
ENV PORT=7860
EXPOSE 7860
CMD ["/app/start.sh"]
