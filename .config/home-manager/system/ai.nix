{ pkgs, ... }: {

  # AMD Radeon RX 580
  # Codestral Mamba 7B
  # Qwen 3.5 4B
  # ollama run qwen2.5-coder:7b
  # ollama run qwen2.5-coder:3b
  # ollama run codestral
  services = {
    ollama = {
      enable = true;
      package = pkgs.ollama-vulkan; # ROCm is not supported.
    };
  };

  # aider --model ollama_chat/mistral
  environment.systemPackages = [
    pkgs.aider-chat
  ];

  # OLLAMA_CONTEXT_LENGTH=8192 ollama serve
  # aider --model ollama_chat/qwen2.5-coder <model>
  environment.variables = {
    OLLAMA_CONTEXT_LENGTH = "8192";
    OLLAMA_API_BASE = "http://127.0.0.1:11434";
    AIDER_MODEL = "ollama/qwen2.5-coder:7b";
  };
}
