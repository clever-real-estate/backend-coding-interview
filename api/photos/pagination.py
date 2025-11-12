from rest_framework.pagination import PageNumberPagination

class PhotoPagination(PageNumberPagination):
    page_size = 100       # default page size
    page_size_query_param = "page_size"  # allow client to change page size
    max_page_size = 500
