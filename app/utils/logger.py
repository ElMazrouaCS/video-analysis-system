import logging
import sys


def setup_logger(name: str, level=logging.INFO):
    """
    Configure un logger avec format professionnel.
    
    Args:
        name (str): Nom du logger (ex: "Orchestrator")
        level: Niveau de log (DEBUG < INFO < WARNING < ERROR < CRITICAL)
    
    Returns:
        logging.Logger: Logger configuré prêt à l'emploi
    
    Exemple d'utilisation :
        >>> logger = setup_logger("MyApp")
        >>> logger.info("Application démarrée")
        [2024-02-07 14:30:15] [MyApp] [INFO] Application démarrée
    """
    
    # Récupère (ou crée) un logger avec ce nom
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Handler = "destination" des logs (ici : console)
    handler = logging.StreamHandler(sys.stdout)
    
    # Formatter = mise en forme du message
    formatter = logging.Formatter(
        '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger 
