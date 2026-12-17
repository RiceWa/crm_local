import argparse
import os
import socket

# Figure out the computer's IP address
def lan_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packet sent; just picks a route
            return s.getsockname()[0]
    except OSError:
        return "this-computers-ip"

def main():

    # Allow setting flags for specific settings
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--local-only", action="store_true")
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()

    # Django Setup
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    from django.core.management import call_command
    django.setup()
    call_command("migrate", interactive=False, verbosity=0)
    call_command("collectstatic", interactive=False, verbosity=0)

    from waitress import serve
    from config.wsgi import application

    # Starting the server
    host = "127.0.0.1" if args.local_only else "0.0.0.0"
    print("\nCRM is running.")
    print(f"  On this computer:     http://localhost:{args.port}")
    if not args.local_only:
        print(f"  From other computers: http://{lan_address()}:{args.port}")
    print("\nPress Ctrl+C to stop.\n")

    serve(
        application,
        host=host,
        port=args.port,
        threads=args.threads,
        trusted_proxy="127.0.0.1",
        trusted_proxy_headers={"x-forwarded-proto"},
        clear_untrusted_proxy_headers=True,
    )

# Main only runs when executed directly
if __name__ == "__main__":
    main()