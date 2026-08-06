## KNMI UV index

I wanna get the current day UV index, here is a simple python proof of concept. I'll later implement this on a ESP32 with e-ink display.

Anyone can create a KNMI account and register for an API token, [check it out](https://dataplatform.knmi.nl/)


https://developer.dataplatform.knmi.nl/open-data-api#

endpoints

listing the files `https://api.dataplatform.knmi.nl/open-data/v1/datasets/uv_index/versions/1.0/files`.

zonkrachtverwachting_202608050000.txt


```bash
source secret.env
```


List the datasets aka files avaliable
```bash
curl --location --request GET -G \
    "https://api.dataplatform.knmi.nl/open-data/v1/datasets/uv_index/versions/1.0/files" \
    -d maxKeys=2 \
    -d sorting=desc \
    --header "Authorization: $API_KEY"
```

Get the temporary download URL for the selected file
```bash
curl --location --request GET -G \
    "https://api.dataplatform.knmi.nl/open-data/v1/datasets/uv_index/versions/1.0/files/zonkrachtverwachting_202608050000.txt/url" \
    --header "Authorization: $API_KEY"
```
