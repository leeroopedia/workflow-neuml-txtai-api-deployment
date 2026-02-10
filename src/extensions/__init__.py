"""
Custom extensions for the txtai API server.

Extensions are callables that receive the FastAPI application instance
and can modify it (add middleware, extra routes, etc.).

To use an extension, set the EXTENSIONS environment variable:
    EXTENSIONS=src.extensions.cors.CORSExtension
"""
