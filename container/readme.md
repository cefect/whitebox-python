## Build Images: deploy
from WSL:
```bash

#set the image name
IMAGE_NAME='cefect/fdsc2:deploy-v0.6'

# build the container
docker buildx build -f container/Dockerfile -t $IMAGE_NAME --target deploy .
 
 

# dump installed packages + conda env with one container invocation
docker run --rm -v "$PWD/container:/out" $IMAGE_NAME bash -lc "conda run -n deploy python -m pip freeze > /out/pip-freeze-deploy.txt && conda env export -n deploy > /out/conda-env-deploy.lock.yml"
```

push to Docker Hub
```bash
# push
docker push $IMAGE_NAME

```

 
## Build Images: 
from WSL
```bash
export IMAGE_NAME='cefect/wbt:v2.4.0'
docker buildx build -f container/Dockerfile -t $IMAGE_NAME .
```

explore
```bash
# enter w/ bash terminal
docker run -it --rm $IMAGE_NAME bash

#run the smoke test script
docker run -it --rm $IMAGE_NAME bash -c "python /workspace/container/smoke_test_whitebox.py"
```



 
update the .devcontainer/compose
```bash
 
yq -y -i '.services.dev.image = env.IMAGE_NAME' .devcontainer/docker-compose.yml
```
