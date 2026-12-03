# Vendored runtime wheel

easy_tdx-1.20.8-py3-none-any.whl is built from upstream [yanwei99521/easy-tdx](https://github.com/yanwei99521/easy-tdx), commit 41e56376fafa3abae0f6538f271eafd6af26d27f.

The pinned upstream pyproject.toml force-includes web-ui/dist, which is absent from that commit. The wheel was built after removing only that force-include entry. The Python package files and packages setting are unchanged. The project does not use the optional web UI; requirements.txt installs this local wheel so a fresh checkout does not need to rebuild the upstream source.

SHA-256:

    8bec61e2d8fa55801e8c22dad2a6f8c3ef91e9ce97ef5c395ebe299bcd40163f