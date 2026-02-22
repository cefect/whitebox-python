 
## Build Images: 
from WSL
```bash
export IMAGE_NAME='cefect/wbt:v2.4.0.1'
docker buildx build -f container/Dockerfile -t $IMAGE_NAME .
```

explore
```bash
# enter w/ bash terminal
docker run -it --rm $IMAGE_NAME bash

#run the smoke test script
docker run -it --rm $IMAGE_NAME bash -c "conda run -n wbt python /workspace/container/smoke_test_whitebox.py"

# export the envs
docker run --rm -v "$PWD/container:/out" "$IMAGE_NAME" \
  bash -lc "conda run -n wbt python -m pip freeze > /out/pip-freeze-wbt.txt && \
  conda env export -n wbt > /out/conda-env-wbt.lock.yml"
```

push to dockerhub
```bash
docker push $IMAGE_NAME
```



 
update the .devcontainer/compose
```bash
 
yq -y -i '.services.dev.image = env.IMAGE_NAME' .devcontainer/docker-compose.yml
```
