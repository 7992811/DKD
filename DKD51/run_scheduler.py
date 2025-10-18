from app.scheduler import main
if __name__ == "__main__":
    import asyncio, logging
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    asyncio.run(main())
