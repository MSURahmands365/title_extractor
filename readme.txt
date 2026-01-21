to make a image with storage 
docker run -d --name redis-stack -p 6379:6379 -p 8001:8001 -v redis_data:/data redis/redis-stack:latest
to check images 
docker ps
to check if Redis is storing 
docker exec -it redis-stack redis-cli SCAN 0