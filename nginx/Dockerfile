FROM nginx:alpine

# Копируем конфиг и фронтенд внутрь образа (вместо volume)
COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf
COPY frontend/ /usr/share/nginx/html/

# Даём права на чтение nginx (UID 101 в alpine)
RUN chown -R nginx:nginx /usr/share/nginx/html && \
    chmod -R u+rX /usr/share/nginx/html
