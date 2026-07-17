CREATE DATABASE  IF NOT EXISTS `ddos_system` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `ddos_system`;
-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: ddos_system
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `attackers_log`
--

DROP TABLE IF EXISTS `attackers_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `attackers_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ip_address` varchar(50) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `severity` varchar(20) DEFAULT NULL,
  `packet_rate` float DEFAULT NULL,
  `timestamp` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=66 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `attackers_log`
--

LOCK TABLES `attackers_log` WRITE;
/*!40000 ALTER TABLE `attackers_log` DISABLE KEYS */;
INSERT INTO `attackers_log` VALUES (1,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:29'),(2,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:29'),(3,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:30'),(4,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:31'),(5,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:32'),(6,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:33'),(7,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:34'),(8,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:35'),(9,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:36'),(10,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:38'),(11,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:39'),(12,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:40'),(13,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:41'),(14,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:42'),(15,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:43'),(16,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:44'),(17,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:45'),(18,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:46'),(19,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:47'),(20,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:48'),(21,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:49'),(22,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:50'),(23,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:51'),(24,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:52'),(25,'127.0.1.1','DDoS','High',400,'2025-12-18 18:17:53'),(26,'127.0.1.1','RATE_LIMITED','-',0,'2025-12-18 18:17:53'),(27,'127.0.1.1','BLOCKED','-',0,'2025-12-18 18:18:04'),(28,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:32'),(29,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:32'),(30,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:33'),(31,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:34'),(32,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:35'),(33,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:36'),(34,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:37'),(35,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:38'),(36,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:39'),(37,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:41'),(38,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:42'),(39,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:43'),(40,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:44'),(41,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:45'),(42,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:46'),(43,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:47'),(44,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:49'),(45,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:50'),(46,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:51'),(47,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:52'),(48,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:53'),(49,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:54'),(50,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:55'),(51,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:56'),(52,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:58'),(53,'127.0.0.7','DDoS','High',400,'2025-12-18 18:28:59'),(54,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:00'),(55,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:01'),(56,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:02'),(57,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:03'),(58,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:04'),(59,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:05'),(60,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:06'),(61,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:08'),(62,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:09'),(63,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:10'),(64,'127.0.0.7','DDoS','High',400,'2025-12-18 18:29:11'),(65,'127.0.0.7','BLOCKED','-',0,'2025-12-18 18:29:13');
/*!40000 ALTER TABLE `attackers_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ip_controls`
--

DROP TABLE IF EXISTS `ip_controls`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ip_controls` (
  `ip_address` varchar(50) NOT NULL,
  `action` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`ip_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ip_controls`
--

LOCK TABLES `ip_controls` WRITE;
/*!40000 ALTER TABLE `ip_controls` DISABLE KEYS */;
INSERT INTO `ip_controls` VALUES ('127.0.0.7','BLOCK'),('127.0.1.1','BLOCK');
/*!40000 ALTER TABLE `ip_controls` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-12-18 18:37:32
