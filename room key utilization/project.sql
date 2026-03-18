/*
SQLyog Ultimate v13.1.1 (64 bit)
MySQL - 12.0.2-MariaDB : Database - roomkey_db
*********************************************************************
*/

/*!40101 SET NAMES utf8 */;

/*!40101 SET SQL_MODE=''*/;

/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/`roomkey_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci */;

USE `roomkey_db`;

/*Table structure for table `auth_group` */

DROP TABLE IF EXISTS `auth_group`;

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `auth_group` */

insert  into `auth_group`(`id`,`name`) values 
(1,'Administrator'),
(2,'Staff');

/*Table structure for table `auth_group_permissions` */

DROP TABLE IF EXISTS `auth_group_permissions`;

CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `auth_group_permissions` */

/*Table structure for table `auth_permission` */

DROP TABLE IF EXISTS `auth_permission`;

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `auth_permission` */

insert  into `auth_permission`(`id`,`name`,`content_type_id`,`codename`) values 
(1,'Can add log entry',1,'add_logentry'),
(2,'Can change log entry',1,'change_logentry'),
(3,'Can delete log entry',1,'delete_logentry'),
(4,'Can view log entry',1,'view_logentry'),
(5,'Can add permission',2,'add_permission'),
(6,'Can change permission',2,'change_permission'),
(7,'Can delete permission',2,'delete_permission'),
(8,'Can view permission',2,'view_permission'),
(9,'Can add group',3,'add_group'),
(10,'Can change group',3,'change_group'),
(11,'Can delete group',3,'delete_group'),
(12,'Can view group',3,'view_group'),
(13,'Can add user',4,'add_user'),
(14,'Can change user',4,'change_user'),
(15,'Can delete user',4,'delete_user'),
(16,'Can view user',4,'view_user'),
(17,'Can add content type',5,'add_contenttype'),
(18,'Can change content type',5,'change_contenttype'),
(19,'Can delete content type',5,'delete_contenttype'),
(20,'Can view content type',5,'view_contenttype'),
(21,'Can add session',6,'add_session'),
(22,'Can change session',6,'change_session'),
(23,'Can delete session',6,'delete_session'),
(24,'Can view session',6,'view_session'),
(25,'Can add room',7,'add_room'),
(26,'Can change room',7,'change_room'),
(27,'Can delete room',7,'delete_room'),
(28,'Can view room',7,'view_room'),
(29,'Can add instructor',8,'add_instructor'),
(30,'Can change instructor',8,'change_instructor'),
(31,'Can delete instructor',8,'delete_instructor'),
(32,'Can view instructor',8,'view_instructor'),
(33,'Can add transaction log',9,'add_transactionlog'),
(34,'Can change transaction log',9,'change_transactionlog'),
(35,'Can delete transaction log',9,'delete_transactionlog'),
(36,'Can view transaction log',9,'view_transactionlog'),
(37,'Can add schedule',10,'add_schedule'),
(38,'Can change schedule',10,'change_schedule'),
(39,'Can delete schedule',10,'delete_schedule'),
(40,'Can view schedule',10,'view_schedule'),
(41,'Can add key',11,'add_key'),
(42,'Can change key',11,'change_key'),
(43,'Can delete key',11,'delete_key'),
(44,'Can view key',11,'view_key'),
(45,'Can add room history',12,'add_roomhistory'),
(46,'Can change room history',12,'change_roomhistory'),
(47,'Can delete room history',12,'delete_roomhistory'),
(48,'Can view room history',12,'view_roomhistory');

/*Table structure for table `auth_user` */

DROP TABLE IF EXISTS `auth_user`;

CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `auth_user` */

insert  into `auth_user`(`id`,`password`,`last_login`,`is_superuser`,`username`,`first_name`,`last_name`,`email`,`is_staff`,`is_active`,`date_joined`) values 
(1,'pbkdf2_sha256$1000000$cg47lYL3a1RUrNVa0VzDjB$O+hsXpy+kzy0U7IbGWXVUoj+WtZrx5OzBDco1b6WDVg=',NULL,1,'von','','','vergarajustin636@gmail.com',1,1,'2025-11-13 02:23:50.303737'),
(2,'pbkdf2_sha256$1000000$u8ZtbxWzbwxJetMMUWMNUY$8iI9+b03Fzysl2epoqzeuf66psrcDelkR2nZBe0asEo=','2025-11-13 05:55:18.415803',1,'admin','','','',1,1,'2025-11-13 03:05:20.608126'),
(3,'pbkdf2_sha256$1000000$F2E6qR0FEtwxtRgUwVRSb0$U5Tx7OaB4+kckyBS4djImIm6prHUJ7scLsoSwn37Q3g=','2025-11-20 03:03:46.180370',0,'earl','','','',1,1,'2025-11-13 03:05:20.622273'),
(4,'pbkdf2_sha256$1000000$1G5Whl6Rnb0c5NsWtadllO$rwjqxaSB+q/O9kCcP/IUfexxeMpmKrRLudSFMDi1j9Y=',NULL,0,'vonvon','','','',1,1,'2025-11-13 03:09:36.044495'),
(5,'pbkdf2_sha256$1000000$nJLlJGkw1lyu3ssnlNam4W$ELLyk7AljHjVg3WVesGMST9qSeNiUNO6iFFzYrA66fE=','2025-11-13 05:45:36.532088',0,'men','MENDOZA','FERNANDO','',1,1,'2025-11-13 05:45:27.167217'),
(6,'pbkdf2_sha256$1000000$WdbpRMuN16QP6hQSWbaUuS$BilpAuwsHKu0Wc+OUjFX2bEREIqIWxfgJkgEY67Lbgs=','2025-11-20 03:04:09.370452',0,'it001','Liezl','Abuzo','',1,1,'2025-11-13 05:55:35.538426');

/*Table structure for table `auth_user_groups` */

DROP TABLE IF EXISTS `auth_user_groups`;

CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `auth_user_groups` */

insert  into `auth_user_groups`(`id`,`user_id`,`group_id`) values 
(5,1,1),
(1,2,1),
(2,4,2),
(3,5,2),
(4,6,1);

/*Table structure for table `auth_user_user_permissions` */

DROP TABLE IF EXISTS `auth_user_user_permissions`;

CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `auth_user_user_permissions` */

/*Table structure for table `django_admin_log` */

DROP TABLE IF EXISTS `django_admin_log`;

CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `django_admin_log` */

/*Table structure for table `django_content_type` */

DROP TABLE IF EXISTS `django_content_type`;

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `django_content_type` */

insert  into `django_content_type`(`id`,`app_label`,`model`) values 
(1,'admin','logentry'),
(3,'auth','group'),
(2,'auth','permission'),
(4,'auth','user'),
(5,'contenttypes','contenttype'),
(8,'roomkeyutilization','instructor'),
(11,'roomkeyutilization','key'),
(7,'roomkeyutilization','room'),
(12,'roomkeyutilization','roomhistory'),
(10,'roomkeyutilization','schedule'),
(9,'roomkeyutilization','transactionlog'),
(6,'sessions','session');

/*Table structure for table `django_migrations` */

DROP TABLE IF EXISTS `django_migrations`;

CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `django_migrations` */

insert  into `django_migrations`(`id`,`app`,`name`,`applied`) values 
(1,'contenttypes','0001_initial','2025-11-13 02:23:06.415245'),
(2,'auth','0001_initial','2025-11-13 02:23:07.467441'),
(3,'admin','0001_initial','2025-11-13 02:23:07.725653'),
(4,'admin','0002_logentry_remove_auto_add','2025-11-13 02:23:07.733916'),
(5,'admin','0003_logentry_add_action_flag_choices','2025-11-13 02:23:07.745866'),
(6,'contenttypes','0002_remove_content_type_name','2025-11-13 02:23:07.938231'),
(7,'auth','0002_alter_permission_name_max_length','2025-11-13 02:23:08.066866'),
(8,'auth','0003_alter_user_email_max_length','2025-11-13 02:23:08.150325'),
(9,'auth','0004_alter_user_username_opts','2025-11-13 02:23:08.158803'),
(10,'auth','0005_alter_user_last_login_null','2025-11-13 02:23:08.271413'),
(11,'auth','0006_require_contenttypes_0002','2025-11-13 02:23:08.277109'),
(12,'auth','0007_alter_validators_add_error_messages','2025-11-13 02:23:08.290386'),
(13,'auth','0008_alter_user_username_max_length','2025-11-13 02:23:08.427981'),
(14,'auth','0009_alter_user_last_name_max_length','2025-11-13 02:23:08.517619'),
(15,'auth','0010_alter_group_name_max_length','2025-11-13 02:23:08.597214'),
(16,'auth','0011_update_proxy_permissions','2025-11-13 02:23:08.607976'),
(17,'auth','0012_alter_user_first_name_max_length','2025-11-13 02:23:08.687368'),
(18,'sessions','0001_initial','2025-11-13 02:23:08.817640'),
(19,'roomkeyutilization','0001_initial','2025-11-13 06:13:38.312107'),
(20,'roomkeyutilization','0002_room_building','2025-11-13 06:42:58.503495'),
(21,'roomkeyutilization','0003_remove_instructor_user_instructor_email_and_more','2025-11-13 07:41:20.272286');

/*Table structure for table `django_session` */

DROP TABLE IF EXISTS `django_session`;

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `django_session` */

insert  into `django_session`(`session_key`,`session_data`,`expire_date`) values 
('77nzkyqjz7zore9no86286rng9w8gaic','.eJxVjEEOwiAQRe_C2pDAAAWX7j0DGYZBqgaS0q6Md9cmXej2v_f-S0Tc1hq3wUucszgLEKffLSE9uO0g37HduqTe1mVOclfkQYe89szPy-H-HVQc9VsXnJCUt9aqEBQAgfIqIKAOBDxpjcEXnSwx2OwceTbgnPEGE6IqWrw_y3M3dA:1vLqhN:ItRqUb6omNzFb-ckN852bWTUqBKrSSaRXhLDIBqkgKI','2025-12-03 22:30:49.976342'),
('8z8bwzj00jogmxnittzm0020q0nh9t5z','.eJxVjEEOwiAQRe_C2pDAAAWX7j0DGYZBqgaS0q6Md9cmXej2v_f-S0Tc1hq3wUucszgLEKffLSE9uO0g37HduqTe1mVOclfkQYe89szPy-H-HVQc9VsXnJCUt9aqEBQAgfIqIKAOBDxpjcEXnSwx2OwceTbgnPEGE6IqWrw_y3M3dA:1vLuxW:bfGUU40fqggGT4GDz1afVDCOfKSWKir33QZ9kgsdw_o','2025-12-04 03:03:46.187328'),
('seqyzri0ehwft1jonwm3qudnmbcz40q4','.eJxVjMsOwiAQRf-FtSFFZtrBpft-AxlgkKqBpI-V8d-1SRe6veec-1Ket7X4bZHZT0ldVK9Ov1vg-JC6g3Tnems6trrOU9C7og-66LEleV4P9--g8FK-tTEZECzBOQRO2NueKcRoKUMnmaxD64BRBGVgNkIOJSQ0wDQQQ6feH-BVN-A:1vLuxt:hAFRuXXeCyry0n0Dvi9Ywvi43y6sJMAzVeTVbrwcIcg','2025-12-04 03:04:09.382393');

/*Table structure for table `roomkeyutilization_instructor` */

DROP TABLE IF EXISTS `roomkeyutilization_instructor`;

CREATE TABLE `roomkeyutilization_instructor` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `department` varchar(200) NOT NULL,
  `email` varchar(254) NOT NULL,
  `phone` varchar(20) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `roomkeyutilization_instructor` */

insert  into `roomkeyutilization_instructor`(`id`,`name`,`department`,`email`,`phone`) values 
(1,'Joel M. Gumiran','CCSICT','',''),
(2,'Cherry Gumiran','CCSICT','',''),
(3,'Prof. Maria Santos','Computer Science','maria.santos@isu.edu.ph','09123456789'),
(4,'Dr. Juan dela Cruz','Information Technology','juan.delacruz@isu.edu.ph','09198765432'),
(5,'Prof. M. Gumiran','CCSICT','','');

/*Table structure for table `roomkeyutilization_key` */

DROP TABLE IF EXISTS `roomkeyutilization_key`;

CREATE TABLE `roomkeyutilization_key` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(64) NOT NULL,
  `status` varchar(24) NOT NULL,
  `last_updated` datetime(6) NOT NULL,
  `room_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `roomkeyutilization_k_room_id_c537d3cf_fk_roomkeyut` (`room_id`),
  CONSTRAINT `roomkeyutilization_k_room_id_c537d3cf_fk_roomkeyut` FOREIGN KEY (`room_id`) REFERENCES `roomkeyutilization_room` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `roomkeyutilization_key` */

insert  into `roomkeyutilization_key`(`id`,`code`,`status`,`last_updated`,`room_id`) values 
(1,'KEY 101','available','2025-11-20 03:08:56.158409',23),
(6,'KEY 102','available','2025-11-20 03:11:22.441695',24),
(7,'KEY 103','available','2025-11-14 03:35:10.105616',25),
(8,'KEY 104','available','2025-11-14 03:35:16.284504',26),
(9,'KEY RMB 104','borrowed','2025-11-19 22:31:06.504727',22),
(10,'KEY RMB 101','available','2025-11-14 03:35:22.964808',19),
(12,'KEY RMB 103','available','2025-11-14 03:35:27.077518',21),
(13,'KEY RMB 102','available','2025-11-14 03:27:27.693355',20),
(15,'KEY 201','available','2025-11-20 03:18:59.658700',27);

/*Table structure for table `roomkeyutilization_room` */

DROP TABLE IF EXISTS `roomkeyutilization_room`;

CREATE TABLE `roomkeyutilization_room` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `room_no` varchar(64) NOT NULL,
  `room_type` varchar(16) NOT NULL,
  `capacity` int(10) unsigned DEFAULT NULL CHECK (`capacity` >= 0),
  `building` varchar(20) NOT NULL,
  `last_updated` datetime(6) NOT NULL,
  `status` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `room_no` (`room_no`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `roomkeyutilization_room` */

insert  into `roomkeyutilization_room`(`id`,`room_no`,`room_type`,`capacity`,`building`,`last_updated`,`status`) values 
(19,'RMB 101','lab',50,'ramon_magsaysay','2025-11-14 03:35:22.976614','available'),
(20,'RMB 102','lab',50,'ramon_magsaysay','2025-11-14 03:25:29.819050','available'),
(21,'RMB 103','lab',50,'ramon_magsaysay','2025-11-14 03:35:27.095002','available'),
(22,'RMB 104','lab',50,'ramon_magsaysay','2025-11-19 22:31:06.518888','occupied'),
(23,'IT BLDG 101','lec',50,'room_it','2025-11-20 03:08:56.171123','available'),
(24,'IT BLDG 102','lec',50,'room_it','2025-11-20 03:11:22.457799','available'),
(25,'IT BLDG 103','lec',50,'room_it','2025-11-14 03:35:10.116653','available'),
(26,'IT BLDG 104','lec',50,'room_it','2025-11-14 03:35:16.293372','available'),
(27,'IT 201','lec',50,'room_it','2025-11-20 03:18:48.594769','available');

/*Table structure for table `roomkeyutilization_roomhistory` */

DROP TABLE IF EXISTS `roomkeyutilization_roomhistory`;

CREATE TABLE `roomkeyutilization_roomhistory` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `action` varchar(50) NOT NULL,
  `timestamp` datetime(6) NOT NULL,
  `notes` longtext NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `instructor_id` bigint(20) DEFAULT NULL,
  `room_id` bigint(20) NOT NULL,
  `schedule_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `roomkeyutilization_r_created_by_id_d4e23798_fk_auth_user` (`created_by_id`),
  KEY `roomkeyutilization_r_instructor_id_218b0f63_fk_roomkeyut` (`instructor_id`),
  KEY `roomkeyutilization_r_room_id_633fa6b8_fk_roomkeyut` (`room_id`),
  KEY `roomkeyutilization_r_schedule_id_e46adad7_fk_roomkeyut` (`schedule_id`),
  CONSTRAINT `roomkeyutilization_r_created_by_id_d4e23798_fk_auth_user` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `roomkeyutilization_r_instructor_id_218b0f63_fk_roomkeyut` FOREIGN KEY (`instructor_id`) REFERENCES `roomkeyutilization_instructor` (`id`),
  CONSTRAINT `roomkeyutilization_r_room_id_633fa6b8_fk_roomkeyut` FOREIGN KEY (`room_id`) REFERENCES `roomkeyutilization_room` (`id`),
  CONSTRAINT `roomkeyutilization_r_schedule_id_e46adad7_fk_roomkeyut` FOREIGN KEY (`schedule_id`) REFERENCES `roomkeyutilization_schedule` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `roomkeyutilization_roomhistory` */

insert  into `roomkeyutilization_roomhistory`(`id`,`action`,`timestamp`,`notes`,`created_by_id`,`instructor_id`,`room_id`,`schedule_id`) values 
(2,'maintenance','2025-11-14 03:34:07.140384','Room automatically marked as under maintenance - 1 key(s) in maintenance',NULL,NULL,19,NULL),
(3,'maintenance','2025-11-14 03:34:07.177200','Room automatically marked as under maintenance - 1 key(s) in maintenance',NULL,NULL,21,NULL),
(4,'maintenance','2025-11-14 03:34:07.216183','Room automatically marked as under maintenance - 1 key(s) in maintenance',NULL,NULL,22,NULL),
(5,'maintenance','2025-11-14 03:34:07.245195','Room automatically marked as under maintenance - 1 key(s) in maintenance',NULL,NULL,25,NULL),
(6,'maintenance','2025-11-14 03:34:07.267063','Room automatically marked as under maintenance - 1 key(s) in maintenance',NULL,NULL,26,NULL),
(7,'available','2025-11-14 03:35:10.125890','Room automatically marked as available - all keys returned',NULL,NULL,25,NULL),
(8,'available','2025-11-14 03:35:16.305801','Room automatically marked as available - all keys returned',NULL,NULL,26,NULL),
(9,'available','2025-11-14 03:35:22.982070','Room automatically marked as available - all keys returned',NULL,NULL,19,NULL),
(10,'available','2025-11-14 03:35:27.095002','Room automatically marked as available - all keys returned',NULL,NULL,21,NULL),
(11,'available','2025-11-14 03:35:31.110739','Room automatically marked as available - all keys returned',NULL,NULL,22,NULL),
(12,'occupied','2025-11-14 03:36:36.306360','Room automatically marked as occupied - 1 key(s) borrowed',NULL,NULL,22,NULL),
(13,'available','2025-11-14 03:38:18.581481','Room automatically marked as available - all keys returned',NULL,NULL,22,NULL),
(14,'occupied','2025-11-14 03:57:53.598728','Room automatically marked as occupied - 1 key(s) borrowed',NULL,NULL,23,NULL),
(15,'available','2025-11-14 04:04:22.869180','Room automatically marked as available - all keys returned',NULL,NULL,23,NULL),
(16,'occupied','2025-11-19 22:31:06.531595','Room automatically marked as occupied - 1 key(s) borrowed',NULL,NULL,22,NULL),
(17,'occupied','2025-11-20 03:07:35.167357','Room automatically marked as occupied - 1 key(s) borrowed',NULL,NULL,23,NULL),
(18,'occupied','2025-11-20 03:08:14.471641','Room automatically marked as occupied - 1 key(s) borrowed',NULL,NULL,24,NULL),
(19,'available','2025-11-20 03:08:56.185238','Room automatically marked as available - all keys returned',NULL,NULL,23,NULL),
(20,'available','2025-11-20 03:11:22.458905','Room automatically marked as available - all keys returned',NULL,NULL,24,NULL);

/*Table structure for table `roomkeyutilization_schedule` */

DROP TABLE IF EXISTS `roomkeyutilization_schedule`;

CREATE TABLE `roomkeyutilization_schedule` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `subject` varchar(200) NOT NULL,
  `days` varchar(80) NOT NULL,
  `start_time` time(6) NOT NULL,
  `end_time` time(6) NOT NULL,
  `instructor_id` bigint(20) NOT NULL,
  `room_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `roomkeyutilization_s_instructor_id_361c16d9_fk_roomkeyut` (`instructor_id`),
  KEY `roomkeyutilization_s_room_id_7d221ccb_fk_roomkeyut` (`room_id`),
  CONSTRAINT `roomkeyutilization_s_instructor_id_361c16d9_fk_roomkeyut` FOREIGN KEY (`instructor_id`) REFERENCES `roomkeyutilization_instructor` (`id`),
  CONSTRAINT `roomkeyutilization_s_room_id_7d221ccb_fk_roomkeyut` FOREIGN KEY (`room_id`) REFERENCES `roomkeyutilization_room` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `roomkeyutilization_schedule` */

insert  into `roomkeyutilization_schedule`(`id`,`subject`,`days`,`start_time`,`end_time`,`instructor_id`,`room_id`) values 
(5,'Programming Fundamentals','Monday','08:00:00.000000','10:00:00.000000',1,NULL),
(6,'Database Systems','Thursday','13:00:00.000000','15:00:00.000000',1,NULL),
(7,'Web Development','Tuesday','09:00:00.000000','11:00:00.000000',3,NULL),
(8,'Mobile App Development','Friday','14:00:00.000000','16:00:00.000000',3,NULL),
(9,'vvv','monday','11:00:00.000000','02:00:00.000000',4,NULL);

/*Table structure for table `roomkeyutilization_transactionlog` */

DROP TABLE IF EXISTS `roomkeyutilization_transactionlog`;

CREATE TABLE `roomkeyutilization_transactionlog` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `borrowed_at` datetime(6) NOT NULL,
  `returned_at` datetime(6) DEFAULT NULL,
  `status` varchar(24) NOT NULL,
  `borrowed_by_id` int(11) DEFAULT NULL,
  `instructor_id` bigint(20) DEFAULT NULL,
  `key_id` bigint(20) NOT NULL,
  `room_id` bigint(20) DEFAULT NULL,
  `borrower_name` varchar(100) NOT NULL,
  `handled_by_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `roomkeyutilization_t_borrowed_by_id_668790d6_fk_auth_user` (`borrowed_by_id`),
  KEY `roomkeyutilization_t_instructor_id_2ff9ce86_fk_roomkeyut` (`instructor_id`),
  KEY `roomkeyutilization_t_key_id_bac38c94_fk_roomkeyut` (`key_id`),
  KEY `roomkeyutilization_t_room_id_4a799b3d_fk_roomkeyut` (`room_id`),
  KEY `roomkeyutilization_t_handled_by_id_92b21e3c_fk_auth_user` (`handled_by_id`),
  CONSTRAINT `roomkeyutilization_t_borrowed_by_id_668790d6_fk_auth_user` FOREIGN KEY (`borrowed_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `roomkeyutilization_t_handled_by_id_92b21e3c_fk_auth_user` FOREIGN KEY (`handled_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `roomkeyutilization_t_instructor_id_2ff9ce86_fk_roomkeyut` FOREIGN KEY (`instructor_id`) REFERENCES `roomkeyutilization_instructor` (`id`),
  CONSTRAINT `roomkeyutilization_t_key_id_bac38c94_fk_roomkeyut` FOREIGN KEY (`key_id`) REFERENCES `roomkeyutilization_key` (`id`),
  CONSTRAINT `roomkeyutilization_t_room_id_4a799b3d_fk_roomkeyut` FOREIGN KEY (`room_id`) REFERENCES `roomkeyutilization_room` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

/*Data for the table `roomkeyutilization_transactionlog` */

insert  into `roomkeyutilization_transactionlog`(`id`,`borrowed_at`,`returned_at`,`status`,`borrowed_by_id`,`instructor_id`,`key_id`,`room_id`,`borrower_name`,`handled_by_id`) values 
(1,'2025-11-13 07:19:30.674351','2025-11-13 07:22:44.093330','returned',3,1,1,NULL,'Unknown',NULL),
(2,'2025-11-13 07:51:07.600397','2025-11-13 08:11:15.447956','returned',3,2,1,NULL,'Unknown',NULL),
(3,'2025-11-13 09:04:38.209126','2025-11-13 09:47:43.537143','returned',3,3,6,NULL,'Unknown',NULL),
(4,'2025-11-13 09:32:20.143068','2025-11-13 09:47:48.747559','returned',3,4,10,NULL,'Unknown',NULL),
(5,'2025-11-13 09:35:25.421855','2025-11-13 09:47:38.424033','returned',3,3,8,NULL,'Unknown',NULL),
(6,'2025-11-13 09:36:12.427073','2025-11-13 09:47:35.042454','returned',3,2,7,NULL,'Unknown',NULL),
(7,'2025-11-13 09:48:21.705401','2025-11-13 09:49:51.845197','returned',3,3,12,NULL,'Unknown',NULL),
(8,'2025-11-13 09:48:47.612050','2025-11-13 09:49:55.037417','returned',3,5,8,NULL,'Unknown',NULL),
(9,'2025-11-13 09:49:11.184179','2025-11-13 09:49:45.030162','returned',3,5,6,NULL,'Unknown',NULL),
(10,'2025-11-14 01:10:16.062836','2025-11-14 01:12:50.835503','returned',3,3,8,NULL,'Unknown',NULL),
(11,'2025-11-14 01:12:15.455369','2025-11-14 02:17:59.433201','returned',3,1,9,NULL,'Unknown',NULL),
(12,'2025-11-14 03:36:36.254373','2025-11-14 03:38:18.550609','returned',3,2,9,22,'Earl Ivan Nicolas',NULL),
(13,'2025-11-14 03:57:53.527441','2025-11-14 04:04:22.814447','returned',3,1,1,19,'Justin Von T. Vergara',NULL),
(14,'2025-11-19 22:31:06.490476',NULL,'borrowed',3,1,9,22,'Earl Ivan Nicolas',NULL),
(15,'2025-11-20 03:07:35.130330','2025-11-20 03:08:56.141046','returned',3,1,1,23,'Earlaskgiabeg',NULL),
(16,'2025-11-20 03:08:14.423518','2025-11-20 03:11:22.429280','returned',3,2,6,19,'Justin Von T. Vergara',NULL);

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
