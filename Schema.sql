-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1:3306
-- Generation Time: Dec 25, 2026 at 10:27 AM
-- Server version: 8.4.7
-- PHP Version: 8.3.28

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `school_gate`
--

-- --------------------------------------------------------

--
-- Table structure for table `ai_conversations`
--

DROP TABLE IF EXISTS `ai_conversations`;
CREATE TABLE IF NOT EXISTS `ai_conversations` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` int UNSIGNED NOT NULL,
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `title` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'New conversation',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_aiconv_user` (`user_id`,`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `ai_conversations`
--

INSERT INTO `ai_conversations` (`id`, `user_id`, `username`, `title`, `created_at`) VALUES
(7, 1, 'admin', '5x+6=3 find x?', '2026-12-22 14:40:18'),
(8, 1, 'admin', 'Low stock?', '2026-12-22 14:45:53'),
(9, 1, 'admin', 'School overview', '2026-12-23 13:15:02'),
(10, 1, 'admin', 'Low stock?', '2026-12-23 16:37:28');

-- --------------------------------------------------------

--
-- Table structure for table `ai_messages`
--

DROP TABLE IF EXISTS `ai_messages`;
CREATE TABLE IF NOT EXISTS `ai_messages` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `conversation_id` int UNSIGNED NOT NULL,
  `role` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content` mediumtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `source` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_aimsg_conv` (`conversation_id`,`id`)
) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `ai_messages`
--

INSERT INTO `ai_messages` (`id`, `conversation_id`, `role`, `content`, `source`, `created_at`) VALUES
(17, 7, 'user', '5x+6=3 find x?', '', '2026-12-22 14:40:18'),
(18, 7, 'assistant', 'The AI provider is unavailable right now (HTTP 503: [{\n  \"error\": {\n    \"code\": 503,\n    \"message\": \"This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.\",\n    \"status\": \"UNAVAILABLE\"\n  }\n}\n]). No local answer for this question.', 'local', '2026-12-22 14:40:23'),
(19, 7, 'user', 'School overview', '', '2026-12-22 14:42:06'),
(20, 7, 'assistant', 'The AI provider is unavailable (HTTP 503: [{\n  \"error\": {\n    \"code\": 503,\n    \"message\": \"This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.\",\n    \"status\": \"UNAVAILABLE\"\n  }\n}\n]). Local data answer:\n\nSchool overview: 3 active students, 8 staff accounts, 0 on campus now. Fees: 200.00 billed, 0.00 collected, 200.00 outstanding. Source: live database.', 'local', '2026-12-22 14:42:11'),
(21, 8, 'user', 'Low stock?', '', '2026-12-22 14:45:53'),
(22, 8, 'assistant', 'The AI provider is unavailable (ReadTimeout: HTTPSConnectionPool(host=\'generativelanguage.googleapis.com\', port=443): Read timed out. (read timeout=45)). Local data answer:\n\nNo inventory item is at or below its minimum right now.', 'local', '2026-12-22 14:46:39'),
(23, 7, 'user', 'Outstanding fees?', '', '2026-12-22 15:06:26'),
(24, 7, 'assistant', 'Based on the school\'s financial records, the total outstanding fees amount to **200.00**. (Total fees billed: 200.00, Collected: 0.00).', 'provider', '2026-12-22 15:06:35'),
(25, 7, 'user', 'Students at risk?', '', '2026-12-22 16:03:47'),
(26, 7, 'assistant', 'Based on the available academic data, there are no students currently flagged as failing or at risk; in fact, the top-performing students are excelling with averages of 100.0% (Abel Tesfaye in Grade 7 and Selam Girma in Grade 8). \n\n*(Note: While academic performance looks strong, financial records show a total of 200.00 in outstanding fees with 0.00 collected so far, which is an administrative risk point.)*', 'provider', '2026-12-22 16:03:52'),
(27, 8, 'user', 'School overview', '', '2026-12-22 16:05:59'),
(28, 8, 'assistant', 'Here is a quick overview of the school based on the latest available data:\n\n* **Attendance:** There are 3 active students enrolled. No students have arrived today yet, but there have been 38 gate scans over the last 7 days.\n* **Finance:** Total fees billed stand at 200.00, with 0.00 collected so far, leaving an outstanding balance of 200.00 (0.00 collected this month).\n* **Top Academic Performers:** \n  * Abel Tesfaye (Grade 7) — 100.0% average\n  * Selam Girma (Grade 8) — 100.0% average', 'provider', '2026-12-22 16:06:01'),
(29, 9, 'user', 'School overview', '', '2026-12-23 13:15:02'),
(30, 9, 'assistant', 'Here is your school overview based on the current system data:\n\n* **Attendance Today:** 2 of 3 active students have arrived (67%). There are currently 0 students on campus. (50 gate scans recorded in the last 7 days).\n* **Financial Status:** Total fees billed stand at $200.00, with $0.00 collected so far ($0.00 collected this month), leaving an outstanding balance of $200.00.\n* **Early Warning & At-Risk Students:** 2 students are currently flagged. Notably, **Selam Girma** (Grade 8) is on the watch list for attending only 40% of the last 30 days.\n* **Top Academic Performers:** **Abel Tesfaye** (Grade 7) and **Selam Girma** (Grade 8) are leading with 100.0% averages.', 'provider', '2026-12-23 13:15:05'),
(31, 10, 'user', 'Low stock?', '', '2026-12-23 16:37:28'),
(32, 10, 'assistant', 'I do not have access to inventory or stock data. My current system access is limited to finance summary, attendance statistics, early warning flags, and academic top averages.', 'provider', '2026-12-23 16:37:31');

-- --------------------------------------------------------

--
-- Table structure for table `ai_usage`
--

DROP TABLE IF EXISTS `ai_usage`;
CREATE TABLE IF NOT EXISTS `ai_usage` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `provider` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `prompt_tokens` int NOT NULL DEFAULT '0',
  `completion_tokens` int NOT NULL DEFAULT '0',
  `cost_est` decimal(10,6) NOT NULL DEFAULT '0.000000',
  `ok` tinyint(1) NOT NULL DEFAULT '1',
  `detail` varchar(300) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_aiusage` (`username`,`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=36 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `ai_usage`
--

INSERT INTO `ai_usage` (`id`, `username`, `provider`, `prompt_tokens`, `completion_tokens`, `cost_est`, `ok`, `detail`, `created_at`) VALUES
(30, 'admin', 'gemini-3.5-flash-lite', 261, 151, 0.000357, 1, '', '2026-12-22 16:06:01'),
(31, 'admin', 'provider', 0, 0, 0.000000, 1, '261 in / 151 out tokens', '2026-12-22 16:06:01'),
(32, 'admin', 'gemini-3.5-flash-lite', 263, 198, 0.000428, 1, '', '2026-12-23 13:15:05'),
(33, 'admin', 'provider', 0, 0, 0.000000, 1, '263 in / 198 out tokens', '2026-12-23 13:15:05'),
(34, 'admin', 'gemini-3.5-flash-lite', 265, 33, 0.000182, 1, '', '2026-12-23 16:37:31'),
(35, 'admin', 'provider', 0, 0, 0.000000, 1, '265 in / 33 out tokens', '2026-12-23 16:37:31');

-- --------------------------------------------------------

--
-- Table structure for table `annotations`
--

DROP TABLE IF EXISTS `annotations`;
CREATE TABLE IF NOT EXISTS `annotations` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `image` mediumtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `api_tokens`
--

DROP TABLE IF EXISTS `api_tokens`;
CREATE TABLE IF NOT EXISTS `api_tokens` (
  `id` int NOT NULL AUTO_INCREMENT,
  `token_hash` char(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `label` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `scopes` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'read',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `last_used` datetime DEFAULT NULL,
  `revoked` tinyint(1) NOT NULL DEFAULT '0',
  `last_ip` varchar(45) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  UNIQUE KEY `token_hash` (`token_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `applications`
--

DROP TABLE IF EXISTS `applications`;
CREATE TABLE IF NOT EXISTS `applications` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `child_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `gender` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `dob` date DEFAULT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `prev_school` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `guardian_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `address` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'New',
  `student_id` int UNSIGNED DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `applications`
--

INSERT INTO `applications` (`id`, `child_name`, `gender`, `dob`, `grade`, `prev_school`, `guardian_name`, `phone`, `email`, `address`, `status`, `student_id`, `created_at`) VALUES
(2, 'zzz', 'Male', '2017-02-01', 'Grade 5', '4K', 'zz', '+251939633524', 'zekyos29@gmail.com', 'add', 'Enrolled', 3, '2026-12-22 07:10:30'),
(3, 'student robert', 'Male', '2000-04-24', 'Grade 7', 'new Bright', 'Robert', '+251777666024', 'zekyos29@gmail.com', 'addis ababa', 'Enrolled', 4, '2026-12-24 09:55:46');

-- --------------------------------------------------------

--
-- Table structure for table `appointments`
--

DROP TABLE IF EXISTS `appointments`;
CREATE TABLE IF NOT EXISTS `appointments` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `appt_date` date NOT NULL,
  `appt_time` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `student_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `visitor` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `with_whom` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `purpose` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Booked',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `appraisals`
--

DROP TABLE IF EXISTS `appraisals`;
CREATE TABLE IF NOT EXISTS `appraisals` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `staff_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `period` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `rating` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Meets',
  `strengths` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `improve` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `approvals`
--

DROP TABLE IF EXISTS `approvals`;
CREATE TABLE IF NOT EXISTS `approvals` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `kind` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Other',
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `details` text COLLATE utf8mb4_unicode_ci,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Pending',
  `decision_note` text COLLATE utf8mb4_unicode_ci,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `app_pages`
--

DROP TABLE IF EXISTS `app_pages`;
CREATE TABLE IF NOT EXISTS `app_pages` (
  `page` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`page`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `app_pages`
--

INSERT INTO `app_pages` (`page`) VALUES
('accommodation.php'),
('accounts.php'),
('admissions.php'),
('ai_intel.php'),
('analytics.php'),
('annotate.php'),
('apply.php'),
('appointments.php'),
('appraisals.php'),
('approvals.php'),
('assets.php'),
('assignments.php'),
('assistant.php'),
('attendance.php'),
('batches.php'),
('blog.php'),
('budgets.php'),
('campaigns.php'),
('canteen.php'),
('cards.php'),
('coa.php'),
('convocation.php'),
('courses.php'),
('devices.php'),
('discipline.php'),
('documents.php'),
('ebooks.php'),
('esign.php'),
('events.php'),
('exams.php'),
('expenses.php'),
('export_center.php'),
('face.php'),
('facilities.php'),
('faculty.php'),
('fees.php'),
('fleet.php'),
('forum.php'),
('gate.php'),
('helpdesk.php'),
('hostel.php'),
('import.php'),
('index.php'),
('insights.php'),
('integrations.php'),
('inventory.php'),
('journal.php'),
('kpi.php'),
('leave.php'),
('lessons.php'),
('library.php'),
('meal_accounts.php'),
('menu_map.php'),
('moodle.php'),
('notices.php'),
('notifications.php'),
('omr.php'),
('online_exam.php'),
('onlineclass.php'),
('outbox.php'),
('parent.php'),
('payroll.php'),
('placement.php'),
('polls.php'),
('portal_admin.php'),
('portal.php'),
('procurement.php'),
('purchasing.php'),
('questionbank.php'),
('quizzes.php'),
('receipt.php'),
('recruitment.php'),
('reportcard.php'),
('reports.php'),
('roles.php'),
('rooms.php'),
('sales.php'),
('scholarships.php'),
('security.php'),
('settings.php'),
('shop.php'),
('sign.php'),
('social.php'),
('store.php'),
('student.php'),
('students.php'),
('teach.php'),
('thesis.php'),
('ticket_board.php'),
('timesheets.php'),
('timetable.php'),
('transcripts.php'),
('transport.php'),
('trialbalance.php'),
('users.php'),
('visitors.php'),
('webstore.php'),
('whatsapp.php');

-- --------------------------------------------------------

--
-- Table structure for table `archive_attendance`
--

DROP TABLE IF EXISTS `archive_attendance`;
CREATE TABLE IF NOT EXISTS `archive_attendance` (
  `id` bigint UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `event_type` enum('in','out') COLLATE utf8mb4_unicode_ci NOT NULL,
  `scanned_at` datetime NOT NULL,
  `device` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'gate',
  `verified_by` int UNSIGNED DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `archive_audit_log`
--

DROP TABLE IF EXISTS `archive_audit_log`;
CREATE TABLE IF NOT EXISTS `archive_audit_log` (
  `id` bigint UNSIGNED NOT NULL,
  `at` datetime NOT NULL,
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `ip` varchar(45) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `action` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `archive_notifications`
--

DROP TABLE IF EXISTS `archive_notifications`;
CREATE TABLE IF NOT EXISTS `archive_notifications` (
  `id` bigint UNSIGNED NOT NULL,
  `attendance_id` int UNSIGNED NOT NULL DEFAULT '0',
  `guardian_id` int UNSIGNED DEFAULT NULL,
  `channel` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `destination` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `message` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime DEFAULT NULL,
  `sent_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `asset_requests`
--

DROP TABLE IF EXISTS `asset_requests`;
CREATE TABLE IF NOT EXISTS `asset_requests` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `item` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int NOT NULL DEFAULT '1',
  `reason` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Pending',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `assignments`
--

DROP TABLE IF EXISTS `assignments`;
CREATE TABLE IF NOT EXISTS `assignments` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `subject` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `due_date` date DEFAULT NULL,
  `details` text COLLATE utf8mb4_unicode_ci,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `assignments`
--

INSERT INTO `assignments` (`id`, `title`, `subject`, `grade`, `due_date`, `details`, `created_by`, `created_at`) VALUES
(1, 'zz', 'zz', '', '2026-12-24', 'zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz', 'admin', '2026-12-24 09:33:17');

-- --------------------------------------------------------

--
-- Table structure for table `attendance`
--

DROP TABLE IF EXISTS `attendance`;
CREATE TABLE IF NOT EXISTS `attendance` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `event_type` enum('in','out') COLLATE utf8mb4_unicode_ci NOT NULL,
  `scanned_at` datetime NOT NULL,
  `device` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'gate',
  `verified_by` int UNSIGNED DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_student_time` (`student_id`,`scanned_at`),
  KEY `idx_time` (`scanned_at`)
) ENGINE=InnoDB AUTO_INCREMENT=56 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `attendance`
--

INSERT INTO `attendance` (`id`, `student_id`, `event_type`, `scanned_at`, `device`, `verified_by`) VALUES
(1, 1, 'in', '2026-12-16 11:12:29', 'gate', 1),
(2, 1, 'out', '2026-12-16 11:21:42', 'gate', 1),
(3, 2, 'in', '2026-12-16 13:34:43', 'gate', 1),
(4, 1, 'in', '2026-12-16 13:37:55', 'gate', 1),
(5, 1, 'out', '2026-12-16 16:12:29', 'gate', 1),
(6, 1, 'in', '2026-12-16 16:25:31', 'gate', 1),
(7, 1, 'out', '2026-12-16 16:26:14', 'gate', 1),
(8, 1, 'in', '2026-12-16 16:30:27', 'gate', 1),
(9, 1, 'out', '2026-12-17 08:07:01', 'gate', 1),
(10, 2, 'out', '2026-12-17 08:40:01', 'gate', 1),
(11, 2, 'in', '2026-12-17 08:42:03', 'gate', 1),
(12, 2, 'out', '2026-12-17 08:45:30', 'gate', 1),
(13, 2, 'in', '2026-12-17 08:48:32', 'gate', 1),
(14, 2, 'out', '2026-12-17 08:51:00', 'gate', 1),
(15, 2, 'in', '2026-12-17 08:51:47', 'gate', 1),
(16, 2, 'out', '2026-12-17 08:52:44', 'gate', 1),
(17, 2, 'in', '2026-12-17 09:56:45', 'gate', 1),
(18, 2, 'out', '2026-12-17 10:30:12', 'gate', 1),
(19, 2, 'in', '2026-12-17 10:40:32', 'gate', 1),
(20, 1, 'in', '2026-12-17 12:58:58', 'gate', 1),
(21, 1, 'out', '2026-12-17 15:24:38', 'gate', 1),
(22, 1, 'in', '2026-12-17 15:24:53', 'gate', 1),
(23, 1, 'out', '2026-12-17 15:26:44', 'gate', 1),
(24, 1, 'in', '2026-12-17 15:37:18', 'gate', 1),
(25, 1, 'out', '2026-12-17 15:38:33', 'gate', 1),
(26, 1, 'in', '2026-12-17 15:38:46', 'gate', 1),
(27, 1, 'out', '2026-12-17 15:46:32', 'gate', 1),
(28, 1, 'in', '2026-12-17 15:47:12', 'gate', 1),
(29, 1, 'out', '2026-12-17 15:47:45', 'gate', 1),
(30, 1, 'in', '2026-12-17 15:48:33', 'gate', 1),
(31, 1, 'out', '2026-12-17 15:48:57', 'gate', 1),
(32, 1, 'in', '2026-12-17 15:49:16', 'gate', 1),
(33, 1, 'out', '2026-12-17 15:53:02', 'gate', 1),
(34, 1, 'in', '2026-12-19 05:35:40', 'gate', 1),
(35, 1, 'out', '2026-12-19 05:40:41', 'gate', 1),
(36, 1, 'in', '2026-12-19 10:38:42', 'gate', 1),
(37, 1, 'out', '2026-12-19 10:38:56', 'gate', 1),
(38, 1, 'in', '2026-12-19 13:28:56', 'gate', 1),
(39, 1, 'in', '2026-12-22 16:51:34', 'gate', 1),
(40, 1, 'out', '2026-12-22 16:53:51', 'gate', 1),
(41, 1, 'in', '2026-12-22 16:55:01', 'gate', 1),
(42, 1, 'out', '2026-12-22 16:57:19', 'gate', 1),
(43, 1, 'in', '2026-12-22 16:57:44', 'gate', 1),
(44, 1, 'out', '2026-12-22 17:04:17', 'gate', 1),
(45, 1, 'in', '2026-12-22 17:07:31', 'gate', 1),
(46, 1, 'out', '2026-12-22 19:41:59', 'gate', 1),
(47, 1, 'in', '2026-12-23 08:10:17', 'gate', 1),
(48, 1, 'out', '2026-12-23 08:19:55', 'gate', 1),
(49, 1, 'in', '2026-12-23 08:24:39', 'gate', 1),
(50, 1, 'out', '2026-12-23 08:28:22', 'gate', 1),
(51, 1, 'in', '2026-12-23 13:28:58', 'gate', 1),
(52, 1, 'out', '2026-12-24 08:39:52', 'gate', 1),
(53, 3, 'in', '2026-12-24 09:57:32', 'gate', 1),
(54, 3, 'out', '2026-12-24 13:32:47', 'gate', 1),
(55, 1, 'in', '2026-12-25 11:17:31', 'gate', 1);

-- --------------------------------------------------------

--
-- Table structure for table `audit_log`
--

DROP TABLE IF EXISTS `audit_log`;
CREATE TABLE IF NOT EXISTS `audit_log` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `at` datetime NOT NULL,
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `ip` varchar(45) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `action` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `idx_at` (`at`),
  KEY `idx_user` (`username`),
  KEY `idx_audit_at` (`at`)
) ENGINE=InnoDB AUTO_INCREMENT=275 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `audit_log`
--

INSERT INTO `audit_log` (`id`, `at`, `username`, `ip`, `action`) VALUES
(1, '2026-12-21 10:23:55', 'admin', '127.0.0.1', 'signed in'),
(2, '2026-12-21 10:24:22', 'admin', '127.0.0.1', 'settings.php rollover'),
(3, '2026-12-21 11:26:08', 'admin', '127.0.0.1', 'signed in'),
(4, '2026-12-21 12:41:16', 'admin', '127.0.0.1', 'settings.php rollover'),
(5, '2026-12-21 12:44:48', 'admin', '127.0.0.1', 'liveclass.php create'),
(6, '2026-12-21 12:44:48', 'admin', '127.0.0.1', 'live class created on Google Meet: gg'),
(7, '2026-12-21 12:52:30', 'admin', '127.0.0.1', 'signed in'),
(8, '2026-12-22 05:46:48', 'admin', '127.0.0.1', 'signed in'),
(9, '2026-12-22 05:59:30', 'admin', '127.0.0.1', 'signed in'),
(10, '2026-12-22 06:02:54', 'admin', '127.0.0.1', 'signed in'),
(11, '2026-12-22 06:04:51', 'admin', '127.0.0.1', 'signed in'),
(12, '2026-12-22 06:10:02', 'admin', '127.0.0.1', 'signed in'),
(13, '2026-12-22 06:22:45', 'admin', '127.0.0.1', 'signed in'),
(14, '2026-12-22 06:32:22', 'admin', '127.0.0.1', 'signed in'),
(15, '2026-12-22 06:50:19', 'admin', '127.0.0.1', 'security.php 2fa_start'),
(16, '2026-12-22 06:50:22', 'admin', '127.0.0.1', 'security.php 2fa_start'),
(17, '2026-12-22 06:50:23', 'admin', '127.0.0.1', 'security.php 2fa_start'),
(18, '2026-12-22 06:54:48', 'admin', '127.0.0.1', 'portal_admin.php pin'),
(19, '2026-12-22 06:55:08', 'admin', '127.0.0.1', 'portal.php login'),
(20, '2026-12-22 06:57:01', 'admin', '127.0.0.1', 'signed in'),
(21, '2026-12-22 07:10:08', 'admin', '127.0.0.1', 'apply.php submit'),
(22, '2026-12-22 07:10:30', 'admin', '127.0.0.1', 'apply.php submit'),
(23, '2026-12-22 07:15:35', 'admin', '127.0.0.1', 'signed in'),
(24, '2026-12-22 07:18:26', 'admin', '127.0.0.1', 'portal.php login'),
(25, '2026-12-22 07:21:55', 'admin', '127.0.0.1', 'signed in'),
(26, '2026-12-22 07:50:10', 'admin', '127.0.0.1', 'admissions.php reject #1'),
(27, '2026-12-22 07:50:15', 'admin', '127.0.0.1', 'admissions.php enroll #2'),
(28, '2026-12-22 07:51:11', 'admin', '127.0.0.1', 'parent.php send'),
(29, '2026-12-22 07:51:23', 'admin', '127.0.0.1', 'parent.php verify'),
(30, '2026-12-22 07:53:35', 'admin', '127.0.0.1', 'questionbank.php save'),
(31, '2026-12-22 07:53:35', 'admin', '127.0.0.1', 'question bank: save'),
(32, '2026-12-22 07:53:45', 'admin', '127.0.0.1', 'questionbank.php import_quiz #1'),
(33, '2026-12-22 07:55:01', 'admin', '127.0.0.1', 'assistant.php send'),
(34, '2026-12-22 07:55:49', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(35, '2026-12-22 07:57:51', 'admin', '127.0.0.1', 'omr.php create'),
(36, '2026-12-22 07:57:59', 'admin', '127.0.0.1', 'omr.php create'),
(37, '2026-12-22 07:58:21', 'admin', '127.0.0.1', 'omr.php create'),
(38, '2026-12-22 08:02:01', 'admin', '127.0.0.1', 'rooms.php submit'),
(39, '2026-12-22 08:02:59', 'hrm', '127.0.0.1', 'failed sign-in'),
(40, '2026-12-22 08:03:07', 'hrm', '127.0.0.1', 'signed in'),
(41, '2026-12-22 08:03:31', 'admin', '127.0.0.1', 'signed in'),
(42, '2026-12-22 11:34:58', 'admin', '127.0.0.1', 'roles.php save'),
(43, '2026-12-22 11:35:07', 'hrm', '127.0.0.1', 'failed sign-in'),
(44, '2026-12-22 11:35:14', 'hrm', '127.0.0.1', 'signed in'),
(45, '2026-12-22 08:37:12', 'admin', '127.0.0.1', 'signed in'),
(46, '2026-12-22 08:40:10', 'admin', '127.0.0.1', 'signed in'),
(47, '2026-12-22 08:41:15', 'hrm', '127.0.0.1', 'signed in'),
(48, '2026-12-22 08:41:31', 'admin', '127.0.0.1', 'signed in'),
(49, '2026-12-22 08:42:44', 'admin', '127.0.0.1', 'online_exam.php create'),
(50, '2026-12-22 08:43:05', 'admin', '127.0.0.1', 'online_exam.php create'),
(51, '2026-12-22 08:44:13', 'admin', '127.0.0.1', 'settings.php rollover'),
(52, '2026-12-22 08:44:14', 'admin', '127.0.0.1', 'school-year rollover: 3 grades moved, 0 graduated'),
(53, '2026-12-22 11:53:58', 'admin', '127.0.0.1', 'roles.php save'),
(54, '2026-12-22 11:54:07', 'hrm', '127.0.0.1', 'signed in'),
(55, '2026-12-22 13:06:36', 'admin', '127.0.0.1', 'signed in'),
(56, '2026-12-22 13:09:09', 'admin', '127.0.0.1', 'roles.php save'),
(57, '2026-12-22 13:09:22', 'admin', '127.0.0.1', 'signed in'),
(58, '2026-12-22 13:09:33', 'hrm', '127.0.0.1', 'signed in'),
(59, '2026-12-22 13:10:13', 'admin', '127.0.0.1', 'signed in'),
(60, '2026-12-22 13:10:55', 'admin', '127.0.0.1', 'roles.php add'),
(61, '2026-12-22 13:11:17', 'admin', '127.0.0.1', 'roles.php save'),
(62, '2026-12-22 13:11:43', 'admin', '127.0.0.1', 'users.php submit'),
(63, '2026-12-22 13:11:58', 'dir', '127.0.0.1', 'signed in'),
(64, '2026-12-22 13:17:16', 'admin', '127.0.0.1', 'signed in'),
(65, '2026-12-22 13:17:34', 'dir', '127.0.0.1', 'failed sign-in'),
(66, '2026-12-22 13:17:41', 'dir', '127.0.0.1', 'signed in'),
(67, '2026-12-22 13:18:09', 'admin', '127.0.0.1', 'signed in'),
(68, '2026-12-22 13:20:21', 'admin', '127.0.0.1', 'users.php delete #8'),
(69, '2026-12-22 13:20:36', 'admin', '127.0.0.1', 'users.php submit'),
(70, '2026-12-22 13:25:30', 'admin', '127.0.0.1', 'users.php submit'),
(71, '2026-12-22 13:26:00', 'lib', '127.0.0.1', 'signed in'),
(72, '2026-12-22 13:26:08', 'lib', '127.0.0.1', 'timesheets.php in'),
(73, '2026-12-22 13:26:12', 'lib', '127.0.0.1', 'timesheets.php out'),
(74, '2026-12-22 13:26:13', 'lib', '127.0.0.1', 'timesheets.php in'),
(75, '2026-12-22 13:27:23', 'admin', '127.0.0.1', 'signed in'),
(76, '2026-12-22 13:30:55', 'admin', '127.0.0.1', 'assistant.php open #1'),
(77, '2026-12-22 13:30:55', 'admin', '127.0.0.1', 'assistant.php open #1'),
(78, '2026-12-22 13:31:42', 'admin', '127.0.0.1', 'portal.php login'),
(79, '2026-12-22 13:41:42', 'admin', '127.0.0.1', 'failed sign-in'),
(80, '2026-12-22 13:41:46', 'admin', '127.0.0.1', 'failed sign-in'),
(81, '2026-12-22 13:41:50', 'admin', '127.0.0.1', 'failed sign-in'),
(82, '2026-12-22 13:41:55', 'admin', '127.0.0.1', 'failed sign-in'),
(83, '2026-12-22 13:42:03', 'admin', '127.0.0.1', 'failed sign-in'),
(84, '2026-12-22 13:54:34', 'hrm', '127.0.0.1', 'signed in'),
(85, '2026-12-22 13:54:51', 'lib', '127.0.0.1', 'signed in'),
(86, '2026-12-22 14:11:19', 'admin', '127.0.0.1', 'signed in'),
(87, '2026-12-22 14:16:27', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(88, '2026-12-22 14:16:34', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(89, '2026-12-22 14:16:37', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(90, '2026-12-22 14:16:49', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(91, '2026-12-22 14:17:12', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(92, '2026-12-22 14:17:15', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(93, '2026-12-22 14:18:02', 'admin', '127.0.0.1', 'assistant.php send'),
(94, '2026-12-22 14:18:23', 'admin', '127.0.0.1', 'assistant.php send'),
(95, '2026-12-22 14:18:30', 'admin', '127.0.0.1', 'assistant.php open #1'),
(96, '2026-12-22 14:18:31', 'admin', '127.0.0.1', 'assistant.php open #1'),
(97, '2026-12-22 14:18:44', 'admin', '127.0.0.1', 'assistant.php open #1'),
(98, '2026-12-22 14:18:56', 'admin', '127.0.0.1', 'assistant.php send'),
(99, '2026-12-22 14:20:26', 'admin', '127.0.0.1', 'assistant.php send'),
(100, '2026-12-22 14:22:11', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(101, '2026-12-22 14:24:42', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(102, '2026-12-22 14:25:21', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(103, '2026-12-22 14:25:25', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(104, '2026-12-22 14:32:03', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(105, '2026-12-22 14:32:14', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(106, '2026-12-22 14:33:32', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(107, '2026-12-22 14:33:37', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(108, '2026-12-22 14:34:31', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(109, '2026-12-22 14:34:34', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(110, '2026-12-22 14:34:48', 'admin', '127.0.0.1', 'assistant.php send'),
(111, '2026-12-22 14:35:14', 'admin', '127.0.0.1', 'assistant.php send'),
(112, '2026-12-22 14:35:20', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(113, '2026-12-22 14:36:37', 'admin', '127.0.0.1', 'assistant.php send'),
(114, '2026-12-22 14:39:53', 'admin', '127.0.0.1', 'assistant.php delete #5'),
(115, '2026-12-22 14:39:55', 'admin', '127.0.0.1', 'assistant.php delete #6'),
(116, '2026-12-22 14:39:57', 'admin', '127.0.0.1', 'assistant.php delete #1'),
(117, '2026-12-22 14:40:00', 'admin', '127.0.0.1', 'assistant.php delete #2'),
(118, '2026-12-22 14:40:03', 'admin', '127.0.0.1', 'assistant.php delete #3'),
(119, '2026-12-22 14:40:05', 'admin', '127.0.0.1', 'assistant.php delete #4'),
(120, '2026-12-22 14:40:18', 'admin', '127.0.0.1', 'assistant.php send'),
(121, '2026-12-22 14:42:00', 'admin', '127.0.0.1', 'assistant.php open #7'),
(122, '2026-12-22 14:42:06', 'admin', '127.0.0.1', 'assistant.php send'),
(123, '2026-12-22 14:45:53', 'admin', '127.0.0.1', 'assistant.php send'),
(124, '2026-12-22 14:53:20', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(125, '2026-12-22 14:53:24', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(126, '2026-12-22 14:53:29', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(127, '2026-12-22 14:54:40', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(128, '2026-12-22 14:54:46', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(129, '2026-12-22 14:54:58', 'admin', '127.0.0.1', 'assistant.php open #7'),
(130, '2026-12-22 14:55:48', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(131, '2026-12-22 14:55:52', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(132, '2026-12-22 14:56:05', 'admin', '127.0.0.1', 'assistant.php save_ai'),
(133, '2026-12-22 14:56:07', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(134, '2026-12-22 14:56:16', 'admin', '127.0.0.1', 'assistant.php open #7'),
(135, '2026-12-22 15:03:20', 'admin', '127.0.0.1', 'assistant.php test_ai'),
(136, '2026-12-22 15:03:25', 'admin', '127.0.0.1', 'assistant.php open #7'),
(137, '2026-12-22 15:03:36', 'admin', '127.0.0.1', 'assistant.php open #7'),
(138, '2026-12-22 15:06:26', 'admin', '127.0.0.1', 'assistant.php send'),
(139, '2026-12-22 15:24:44', 'admin', '127.0.0.1', 'signed in'),
(140, '2026-12-22 15:25:24', 'admin', '127.0.0.1', 'apply.php submit'),
(141, '2026-12-22 15:25:34', 'admin', '127.0.0.1', 'admissions.php delete #1'),
(142, '2026-12-22 15:31:46', 'admin', '127.0.0.1', 'settings.php send_digest_now'),
(143, '2026-12-22 15:31:56', 'admin', '127.0.0.1', 'settings.php rollover'),
(144, '2026-12-22 15:31:56', 'admin', '127.0.0.1', 'school-year rollover: 3 grades moved, 0 graduated'),
(145, '2026-12-22 16:03:37', 'admin', '127.0.0.1', 'assistant.php open #7'),
(146, '2026-12-22 16:03:47', 'admin', '127.0.0.1', 'assistant.php send'),
(147, '2026-12-22 16:05:33', 'admin', '127.0.0.1', 'assistant.php clear_usage'),
(148, '2026-12-22 16:05:39', 'admin', '127.0.0.1', 'assistant.php open #8'),
(149, '2026-12-22 16:05:59', 'admin', '127.0.0.1', 'assistant.php send'),
(150, '2026-12-22 16:22:53', 'admin', '127.0.0.1', 'settings.php save_email'),
(151, '2026-12-22 16:24:23', 'admin', '127.0.0.1', 'settings.php net_test'),
(152, '2026-12-22 16:24:42', 'admin', '127.0.0.1', 'settings.php email_test'),
(153, '2026-12-22 16:25:11', 'admin', '127.0.0.1', 'settings.php save_email'),
(154, '2026-12-22 16:26:38', 'admin', '127.0.0.1', 'settings.php save_sms'),
(155, '2026-12-22 16:26:55', 'admin', '127.0.0.1', 'settings.php save_general'),
(156, '2026-12-22 16:27:42', 'admin', '127.0.0.1', 'signed in'),
(157, '2026-12-22 16:28:05', 'admin', '127.0.0.1', 'settings.php save_general'),
(158, '2026-12-22 16:28:12', 'admin', '127.0.0.1', 'settings.php gen_key'),
(159, '2026-12-22 16:28:26', 'admin', '127.0.0.1', 'settings.php save_general'),
(160, '2026-12-22 16:33:39', 'admin', '127.0.0.1', 'settings.php upload_logo'),
(161, '2026-12-22 16:34:08', 'admin', '127.0.0.1', 'settings.php save_reports'),
(162, '2026-12-22 16:36:20', 'admin', '127.0.0.1', 'signed in'),
(163, '2026-12-22 16:47:18', 'admin', '127.0.0.1', 'signed in'),
(164, '2026-12-22 16:51:05', 'admin', '127.0.0.1', 'students.php save #1'),
(165, '2026-12-22 17:16:43', 'admin', '127.0.0.1', 'parent.php send'),
(166, '2026-12-22 17:17:07', 'admin', '127.0.0.1', 'parent.php verify'),
(167, '2026-12-22 17:21:47', 'admin', '127.0.0.1', 'portal.php login'),
(168, '2026-12-22 17:37:56', 'admin', '127.0.0.1', 'signed in'),
(169, '2026-12-22 17:38:08', 'admin', '127.0.0.1', 'portal.php login'),
(170, '2026-12-22 17:42:36', 'admin', '127.0.0.1', 'signed in'),
(171, '2026-12-22 17:44:30', 'admin', '127.0.0.1', 'parent.php send'),
(172, '2026-12-22 17:44:46', 'admin', '127.0.0.1', 'parent.php verify'),
(173, '2026-12-22 17:55:38', 'admin', '127.0.0.1', 'signed in'),
(174, '2026-12-22 17:56:10', 'admin', '127.0.0.1', 'courses.php submit'),
(175, '2026-12-22 17:57:33', 'admin', '127.0.0.1', 'exams.php create'),
(176, '2026-12-22 18:05:29', 'admin', '127.0.0.1', 'parent.php send'),
(177, '2026-12-22 18:05:40', 'admin', '127.0.0.1', 'parent.php verify'),
(178, '2026-12-22 18:07:49', 'admin', '127.0.0.1', 'signed in'),
(179, '2026-12-22 18:08:14', 'admin', '127.0.0.1', 'parent.php send'),
(180, '2026-12-22 18:08:29', 'admin', '127.0.0.1', 'parent.php send'),
(181, '2026-12-22 18:08:32', 'admin', '127.0.0.1', 'parent.php send'),
(182, '2026-12-22 18:08:42', 'admin', '127.0.0.1', 'parent.php send'),
(183, '2026-12-22 18:08:58', 'admin', '127.0.0.1', 'parent.php send'),
(184, '2026-12-22 18:09:45', 'admin', '127.0.0.1', 'parent.php verify'),
(185, '2026-12-22 18:09:49', 'admin', '127.0.0.1', 'parent.php send'),
(186, '2026-12-22 18:22:43', 'admin', '127.0.0.1', 'parent.php send'),
(187, '2026-12-22 18:23:13', 'admin', '127.0.0.1', 'parent.php verify'),
(188, '2026-12-22 19:05:21', 'admin', '127.0.0.1', 'signed in'),
(189, '2026-12-22 19:15:48', 'admin', '127.0.0.1', 'students.php save #3'),
(190, '2026-12-22 19:16:42', 'admin', '127.0.0.1', 'parent.php send'),
(191, '2026-12-22 19:17:01', 'admin', '127.0.0.1', 'parent.php verify'),
(192, '2026-12-22 19:25:08', 'admoin', '127.0.0.1', 'failed sign-in'),
(193, '2026-12-22 19:25:13', 'admin', '127.0.0.1', 'signed in'),
(194, '2026-12-22 19:40:12', 'admin', '127.0.0.1', 'signed in'),
(195, '2026-12-22 19:51:43', 'admin', '127.0.0.1', 'portal.php login'),
(196, '2026-12-23 08:01:07', 'admin', '127.0.0.1', 'signed in'),
(197, '2026-12-23 08:35:30', 'admin', '127.0.0.1', 'face registered STU-1001'),
(198, '2026-12-23 08:36:58', 'admin', '127.0.0.1', 'coa.php seed'),
(199, '2026-12-23 08:36:58', 'admin', '127.0.0.1', 'coa: seed'),
(200, '2026-12-23 08:38:14', 'admin', '127.0.0.1', 'budgets.php submit'),
(201, '2026-12-23 08:39:14', 'admin', '127.0.0.1', 'journal.php add'),
(202, '2026-12-23 08:39:26', 'admin', '127.0.0.1', 'journal.php add'),
(203, '2026-12-23 08:39:54', 'admin', '127.0.0.1', 'journal.php add'),
(204, '2026-12-23 08:40:09', 'admin', '127.0.0.1', 'journal.php add'),
(205, '2026-12-23 08:40:32', 'admin', '127.0.0.1', 'journal.php add'),
(206, '2026-12-23 08:41:16', 'admin', '127.0.0.1', 'expenses.php submit'),
(207, '2026-12-23 08:42:11', 'admin', '127.0.0.1', 'sales.php submit'),
(208, '2026-12-23 08:42:55', 'admin', '127.0.0.1', 'coa.php toggle #1'),
(209, '2026-12-23 08:42:55', 'admin', '127.0.0.1', 'coa: toggle'),
(210, '2026-12-23 08:44:32', 'admin', '127.0.0.1', 'journal.php add'),
(211, '2026-12-23 08:45:09', 'admin', '127.0.0.1', 'journal.php add'),
(212, '2026-12-23 08:45:09', 'admin', '127.0.0.1', 'journal: add'),
(213, '2026-12-23 08:45:46', 'admin', '127.0.0.1', 'coa.php add'),
(214, '2026-12-23 08:45:55', 'admin', '127.0.0.1', 'journal.php post #1'),
(215, '2026-12-23 08:45:55', 'admin', '127.0.0.1', 'journal: post'),
(216, '2026-12-23 13:15:02', 'admin', '127.0.0.1', 'assistant.php send'),
(217, '2026-12-23 13:38:52', 'admin', '127.0.0.1', 'portal.php login'),
(218, '2026-12-23 14:25:47', 'admin', '127.0.0.1', 'signed in'),
(219, '2026-12-23 14:30:17', 'admin', '127.0.0.1', 'security.php submit'),
(220, '2026-12-23 14:43:03', 'admin', '127.0.0.1', 'campaigns.php submit'),
(221, '2026-12-23 14:43:04', 'admin', '127.0.0.1', 'campaigns.php submit'),
(222, '2026-12-23 16:23:44', 'admin', '127.0.0.1', 'omr.php create'),
(223, '2026-12-23 16:26:26', 'admin', '127.0.0.1', 'omr.php create'),
(224, '2026-12-23 16:27:31', 'admin', '127.0.0.1', 'omr.php create'),
(225, '2026-12-23 16:28:35', 'admin', '127.0.0.1', 'omr.php score #1'),
(226, '2026-12-23 16:28:59', 'admin', '127.0.0.1', 'omr.php score #1'),
(227, '2026-12-23 16:29:17', 'admin', '127.0.0.1', 'omr.php score #1'),
(228, '2026-12-23 16:29:53', 'admin', '127.0.0.1', 'omr.php create'),
(229, '2026-12-23 16:30:29', 'admin', '127.0.0.1', 'omr.php create'),
(230, '2026-12-23 16:30:45', 'admin', '127.0.0.1', 'omr.php create'),
(231, '2026-12-23 16:37:28', 'admin', '127.0.0.1', 'assistant.php send'),
(232, '2026-12-24 08:35:21', 'admin', '127.0.0.1', 'signed in'),
(233, '2026-12-24 09:33:17', 'admin', '127.0.0.1', 'assignments.php submit'),
(234, '2026-12-24 09:33:45', 'admin', '127.0.0.1', 'quizzes.php create'),
(235, '2026-12-24 09:34:21', 'admin', '127.0.0.1', 'quizzes.php question'),
(236, '2026-12-24 09:36:35', 'admin', '127.0.0.1', 'quizzes.php question'),
(237, '2026-12-24 09:36:46', 'admin', '127.0.0.1', 'quizzes.php publish'),
(238, '2026-12-24 09:37:20', 'admin', '127.0.0.1', 'portal.php login'),
(239, '2026-12-24 09:39:53', 'admin', '127.0.0.1', 'signed in'),
(240, '2026-12-24 09:55:46', 'admin', '127.0.0.1', 'apply.php submit'),
(241, '2026-12-24 09:56:10', 'admin', '127.0.0.1', 'admissions.php enroll #3'),
(242, '2026-12-24 09:57:16', 'admin', '127.0.0.1', 'students.php save #3'),
(243, '2026-12-24 10:54:04', 'admin', '127.0.0.1', 'signed in'),
(244, '2026-12-24 13:32:39', 'admin', '127.0.0.1', 'students.php save #3'),
(245, '2026-12-24 14:48:26', 'admin', '127.0.0.1', 'batches.php save #0'),
(246, '2026-12-24 14:48:37', 'admin', '127.0.0.1', 'batches.php add #1'),
(247, '2026-12-24 14:48:45', 'admin', '127.0.0.1', 'batches.php save #1'),
(248, '2026-12-24 14:48:55', 'admin', '127.0.0.1', 'batches.php add #1'),
(249, '2026-12-24 14:49:20', 'admin', '127.0.0.1', 'batches.php add #1'),
(250, '2026-12-24 14:49:42', 'admin', '127.0.0.1', 'batches.php save #0'),
(251, '2026-12-24 14:49:49', 'admin', '127.0.0.1', 'batches.php add #2'),
(252, '2026-12-24 14:49:59', 'admin', '127.0.0.1', 'batches.php save #2'),
(253, '2026-12-24 14:50:08', 'admin', '127.0.0.1', 'batches.php add #2'),
(254, '2026-12-24 14:51:29', 'admin', '127.0.0.1', 'timetable.php submit'),
(255, '2026-12-24 14:52:14', 'admin', '127.0.0.1', 'batches.php save #0'),
(256, '2026-12-24 14:52:20', 'admin', '127.0.0.1', 'batches.php add #3'),
(257, '2026-12-24 14:52:28', 'admin', '127.0.0.1', 'batches.php save #3'),
(258, '2026-12-24 14:54:27', 'admin', '127.0.0.1', 'lessons.php submit'),
(259, '2026-12-24 14:54:30', 'admin', '127.0.0.1', 'lessons.php status #1'),
(260, '2026-12-24 14:54:55', 'admin', '127.0.0.1', 'onlineclass.php status #1'),
(261, '2026-12-24 14:55:27', 'admin', '127.0.0.1', 'forum.php thread'),
(262, '2026-12-24 14:55:40', 'admin', '127.0.0.1', 'forum.php reply #1'),
(263, '2026-12-24 14:55:57', 'admin', '127.0.0.1', 'forum.php reply #1'),
(264, '2026-12-24 14:56:12', 'admin', '127.0.0.1', 'forum.php lock #1'),
(265, '2026-12-24 14:56:19', 'admin', '127.0.0.1', 'forum.php lock #1'),
(266, '2026-12-24 14:57:11', 'admin', '127.0.0.1', 'thesis.php submit'),
(267, '2026-12-24 14:57:35', 'admin', '127.0.0.1', 'thesis.php status #1'),
(268, '2026-12-24 14:57:40', 'admin', '127.0.0.1', 'thesis.php status #1'),
(269, '2026-12-24 14:57:43', 'admin', '127.0.0.1', 'thesis.php status #1'),
(270, '2026-12-24 16:43:24', 'admin', '', 'signed in'),
(271, '2026-12-24 16:54:58', 'admin', '', 'signed in'),
(272, '2026-12-25 07:41:18', 'admin', '127.0.0.1', 'signed in'),
(273, '2026-12-25 07:45:40', 'admin', '127.0.0.1', 'signed in'),
(274, '2026-12-25 11:24:37', 'admin', '127.0.0.1', 'signed in');

-- --------------------------------------------------------

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE IF NOT EXISTS `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE IF NOT EXISTS `auth_group_permissions` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissions_group_id_b120cbf9` (`group_id`),
  KEY `auth_group_permissions_permission_id_84c5c92e` (`permission_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE IF NOT EXISTS `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  KEY `auth_permission_content_type_id_2f476e4b` (`content_type_id`)
) ENGINE=MyISAM AUTO_INCREMENT=137 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add content type', 1, 'add_contenttype'),
(2, 'Can change content type', 1, 'change_contenttype'),
(3, 'Can delete content type', 1, 'delete_contenttype'),
(4, 'Can view content type', 1, 'view_contenttype'),
(5, 'Can add permission', 3, 'add_permission'),
(6, 'Can change permission', 3, 'change_permission'),
(7, 'Can delete permission', 3, 'delete_permission'),
(8, 'Can view permission', 3, 'view_permission'),
(9, 'Can add group', 2, 'add_group'),
(10, 'Can change group', 2, 'change_group'),
(11, 'Can delete group', 2, 'delete_group'),
(12, 'Can view group', 2, 'view_group'),
(13, 'Can add user', 34, 'add_user'),
(14, 'Can change user', 34, 'change_user'),
(15, 'Can delete user', 34, 'delete_user'),
(16, 'Can view user', 34, 'view_user'),
(17, 'Can add role', 27, 'add_role'),
(18, 'Can change role', 27, 'change_role'),
(19, 'Can delete role', 27, 'delete_role'),
(20, 'Can view role', 27, 'view_role'),
(21, 'Can add role page', 28, 'add_rolepage'),
(22, 'Can change role page', 28, 'change_rolepage'),
(23, 'Can delete role page', 28, 'delete_rolepage'),
(24, 'Can view role page', 28, 'view_rolepage'),
(25, 'Can add student', 31, 'add_student'),
(26, 'Can change student', 31, 'change_student'),
(27, 'Can delete student', 31, 'delete_student'),
(28, 'Can view student', 31, 'view_student'),
(29, 'Can add assignment', 8, 'add_assignment'),
(30, 'Can change assignment', 8, 'change_assignment'),
(31, 'Can delete assignment', 8, 'delete_assignment'),
(32, 'Can view assignment', 8, 'view_assignment'),
(33, 'Can add event', 13, 'add_event'),
(34, 'Can change event', 13, 'change_event'),
(35, 'Can delete event', 13, 'delete_event'),
(36, 'Can view event', 13, 'view_event'),
(37, 'Can add appointment', 4, 'add_appointment'),
(38, 'Can change appointment', 4, 'change_appointment'),
(39, 'Can delete appointment', 4, 'delete_appointment'),
(40, 'Can view appointment', 4, 'view_appointment'),
(41, 'Can add ticket', 33, 'add_ticket'),
(42, 'Can change ticket', 33, 'change_ticket'),
(43, 'Can delete ticket', 33, 'delete_ticket'),
(44, 'Can view ticket', 33, 'view_ticket'),
(45, 'Can add expense', 14, 'add_expense'),
(46, 'Can change expense', 14, 'change_expense'),
(47, 'Can delete expense', 14, 'delete_expense'),
(48, 'Can view expense', 14, 'view_expense'),
(49, 'Can add inventory item', 19, 'add_inventoryitem'),
(50, 'Can change inventory item', 19, 'change_inventoryitem'),
(51, 'Can delete inventory item', 19, 'delete_inventoryitem'),
(52, 'Can view inventory item', 19, 'view_inventoryitem'),
(53, 'Can add asset request', 7, 'add_assetrequest'),
(54, 'Can change asset request', 7, 'change_assetrequest'),
(55, 'Can delete asset request', 7, 'delete_assetrequest'),
(56, 'Can view asset request', 7, 'view_assetrequest'),
(57, 'Can add faculty', 16, 'add_faculty'),
(58, 'Can change faculty', 16, 'change_faculty'),
(59, 'Can delete faculty', 16, 'delete_faculty'),
(60, 'Can view faculty', 16, 'view_faculty'),
(61, 'Can add appraisal', 5, 'add_appraisal'),
(62, 'Can change appraisal', 5, 'change_appraisal'),
(63, 'Can delete appraisal', 5, 'delete_appraisal'),
(64, 'Can view appraisal', 5, 'view_appraisal'),
(65, 'Can add candidate', 9, 'add_candidate'),
(66, 'Can change candidate', 9, 'change_candidate'),
(67, 'Can delete candidate', 9, 'delete_candidate'),
(68, 'Can view candidate', 9, 'view_candidate'),
(69, 'Can add payroll', 23, 'add_payroll'),
(70, 'Can change payroll', 23, 'change_payroll'),
(71, 'Can delete payroll', 23, 'delete_payroll'),
(72, 'Can view payroll', 23, 'view_payroll'),
(73, 'Can add approval', 6, 'add_approval'),
(74, 'Can change approval', 6, 'change_approval'),
(75, 'Can delete approval', 6, 'delete_approval'),
(76, 'Can view approval', 6, 'view_approval'),
(77, 'Can add course', 11, 'add_course'),
(78, 'Can change course', 11, 'change_course'),
(79, 'Can delete course', 11, 'delete_course'),
(80, 'Can view course', 11, 'view_course'),
(81, 'Can add thesis', 32, 'add_thesis'),
(82, 'Can change thesis', 32, 'change_thesis'),
(83, 'Can delete thesis', 32, 'delete_thesis'),
(84, 'Can view thesis', 32, 'view_thesis'),
(85, 'Can add graduate', 17, 'add_graduate'),
(86, 'Can change graduate', 17, 'change_graduate'),
(87, 'Can delete graduate', 17, 'delete_graduate'),
(88, 'Can view graduate', 17, 'view_graduate'),
(89, 'Can add placement', 24, 'add_placement'),
(90, 'Can change placement', 24, 'change_placement'),
(91, 'Can delete placement', 24, 'delete_placement'),
(92, 'Can view placement', 24, 'view_placement'),
(93, 'Can add facility', 15, 'add_facility'),
(94, 'Can change facility', 15, 'change_facility'),
(95, 'Can delete facility', 15, 'delete_facility'),
(96, 'Can view facility', 15, 'view_facility'),
(97, 'Can add hostel room', 18, 'add_hostelroom'),
(98, 'Can change hostel room', 18, 'change_hostelroom'),
(99, 'Can delete hostel room', 18, 'delete_hostelroom'),
(100, 'Can view hostel room', 18, 'view_hostelroom'),
(101, 'Can add canteen item', 10, 'add_canteenitem'),
(102, 'Can change canteen item', 10, 'change_canteenitem'),
(103, 'Can delete canteen item', 10, 'delete_canteenitem'),
(104, 'Can view canteen item', 10, 'view_canteenitem'),
(105, 'Can add purchase', 26, 'add_purchase'),
(106, 'Can change purchase', 26, 'change_purchase'),
(107, 'Can delete purchase', 26, 'delete_purchase'),
(108, 'Can view purchase', 26, 'view_purchase'),
(109, 'Can add lead', 20, 'add_lead'),
(110, 'Can change lead', 20, 'change_lead'),
(111, 'Can delete lead', 20, 'delete_lead'),
(112, 'Can view lead', 20, 'view_lead'),
(113, 'Can add post', 25, 'add_post'),
(114, 'Can change post', 25, 'change_post'),
(115, 'Can delete post', 25, 'delete_post'),
(116, 'Can view post', 25, 'view_post'),
(117, 'Can add lesson', 21, 'add_lesson'),
(118, 'Can change lesson', 21, 'change_lesson'),
(119, 'Can delete lesson', 21, 'delete_lesson'),
(120, 'Can view lesson', 21, 'view_lesson'),
(121, 'Can add ebook', 12, 'add_ebook'),
(122, 'Can change ebook', 12, 'change_ebook'),
(123, 'Can delete ebook', 12, 'delete_ebook'),
(124, 'Can view ebook', 12, 'view_ebook'),
(125, 'Can add online class', 22, 'add_onlineclass'),
(126, 'Can change online class', 22, 'change_onlineclass'),
(127, 'Can delete online class', 22, 'delete_onlineclass'),
(128, 'Can view online class', 22, 'view_onlineclass'),
(129, 'Can add sale', 29, 'add_sale'),
(130, 'Can change sale', 29, 'change_sale'),
(131, 'Can delete sale', 29, 'delete_sale'),
(132, 'Can view sale', 29, 'view_sale'),
(133, 'Can add social post', 30, 'add_socialpost'),
(134, 'Can change social post', 30, 'change_socialpost'),
(135, 'Can delete social post', 30, 'delete_socialpost'),
(136, 'Can view social post', 30, 'view_socialpost');

-- --------------------------------------------------------

--
-- Table structure for table `batches`
--

DROP TABLE IF EXISTS `batches`;
CREATE TABLE IF NOT EXISTS `batches` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `notes` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `batches`
--

INSERT INTO `batches` (`id`, `name`, `grade`, `start_date`, `end_date`, `notes`, `created_by`, `created_at`) VALUES
(1, 'Grade 9', '', NULL, NULL, '', 'admin', '2026-12-24 14:48:26'),
(2, 'Grdae 10', '9', NULL, NULL, '', 'admin', '2026-12-24 14:49:42'),
(3, 'grade10', 'Grade 10', NULL, NULL, 'ss', 'admin', '2026-12-24 14:52:14');

-- --------------------------------------------------------

--
-- Table structure for table `batch_students`
--

DROP TABLE IF EXISTS `batch_students`;
CREATE TABLE IF NOT EXISTS `batch_students` (
  `batch_id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `added_at` datetime NOT NULL,
  PRIMARY KEY (`batch_id`,`student_id`),
  KEY `idx_student` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `batch_students`
--

INSERT INTO `batch_students` (`batch_id`, `student_id`, `added_at`) VALUES
(1, 3, '2026-12-24 14:48:37'),
(2, 4, '2026-12-24 14:49:50'),
(3, 4, '2026-12-24 14:52:20');

-- --------------------------------------------------------

--
-- Table structure for table `books`
--

DROP TABLE IF EXISTS `books`;
CREATE TABLE IF NOT EXISTS `books` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `author` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `isbn` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `copies` int NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `book_loans`
--

DROP TABLE IF EXISTS `book_loans`;
CREATE TABLE IF NOT EXISTS `book_loans` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `book_id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `issued_on` date NOT NULL,
  `due_on` date NOT NULL,
  `returned_on` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_open` (`returned_on`),
  KEY `book_id` (`book_id`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `budgets`
--

DROP TABLE IF EXISTS `budgets`;
CREATE TABLE IF NOT EXISTS `budgets` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `category` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `period` varchar(7) COLLATE utf8mb4_unicode_ci NOT NULL,
  `note` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_budget` (`category`,`period`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `budgets`
--

INSERT INTO `budgets` (`id`, `category`, `amount`, `period`, `note`, `created_by`, `created_at`) VALUES
(1, 'FEE', 40000.00, 'decembe', 'DEC40000', 'admin', '2026-12-23 08:38:14');

-- --------------------------------------------------------

--
-- Table structure for table `campaigns`
--

DROP TABLE IF EXISTS `campaigns`;
CREATE TABLE IF NOT EXISTS `campaigns` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `subject` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `body` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `sent_count` int NOT NULL DEFAULT '0',
  `failed_count` int NOT NULL DEFAULT '0',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `campaigns`
--

INSERT INTO `campaigns` (`id`, `subject`, `body`, `grade`, `sent_count`, `failed_count`, `created_by`, `created_at`) VALUES
(1, 'dear all tomorrow meeting 2nd quarter', 'dear all tomorrow meeting 2nd quarter', '', 3, 0, 'admin', '2026-12-23 14:43:13'),
(2, 'dear all tomorrow meeting 2nd quarter', 'dear all tomorrow meeting 2nd quarter', '', 3, 0, 'admin', '2026-12-23 14:43:14');

-- --------------------------------------------------------

--
-- Table structure for table `candidates`
--

DROP TABLE IF EXISTS `candidates`;
CREATE TABLE IF NOT EXISTS `candidates` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `full_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `position` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `email` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `notes` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Applied',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `canteen_items`
--

DROP TABLE IF EXISTS `canteen_items`;
CREATE TABLE IF NOT EXISTS `canteen_items` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `item` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` decimal(10,2) NOT NULL DEFAULT '0.00',
  `serve_day` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Every day',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'On sale',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `canteen_orders`
--

DROP TABLE IF EXISTS `canteen_orders`;
CREATE TABLE IF NOT EXISTS `canteen_orders` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `item` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int NOT NULL DEFAULT '1',
  `amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Ordered',
  `order_day` date NOT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_canteen_day` (`order_day`,`status`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `courses`
--

DROP TABLE IF EXISTS `courses`;
CREATE TABLE IF NOT EXISTS `courses` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `teacher` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `hours_per_week` int NOT NULL DEFAULT '0',
  `syllabus` text COLLATE utf8mb4_unicode_ci,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `courses`
--

INSERT INTO `courses` (`id`, `title`, `code`, `grade`, `teacher`, `hours_per_week`, `syllabus`, `created_by`, `created_at`) VALUES
(1, 'zz', 'z1', '', 'zz', 3, 'zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz', 'admin', '2026-12-22 17:56:10');

-- --------------------------------------------------------

--
-- Table structure for table `credentials`
--

DROP TABLE IF EXISTS `credentials`;
CREATE TABLE IF NOT EXISTS `credentials` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `kind` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'fingerprint',
  `value` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `value` (`value`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `devices`
--

DROP TABLE IF EXISTS `devices`;
CREATE TABLE IF NOT EXISTS `devices` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `kind` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'fingerprint',
  `key_hash` char(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `enabled` tinyint(1) NOT NULL DEFAULT '1',
  `last_seen` datetime DEFAULT NULL,
  `last_ip` varchar(45) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `discipline`
--

DROP TABLE IF EXISTS `discipline`;
CREATE TABLE IF NOT EXISTS `discipline` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `incident` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `points` tinyint UNSIGNED NOT NULL DEFAULT '0',
  `incident_date` date NOT NULL,
  `recorded_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `idx_disc_student` (`student_id`,`incident_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE IF NOT EXISTS `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=MyISAM AUTO_INCREMENT=35 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(1, 'contenttypes', 'contenttype'),
(2, 'auth', 'group'),
(3, 'auth', 'permission'),
(4, 'sg', 'appointment'),
(5, 'sg', 'appraisal'),
(6, 'sg', 'approval'),
(7, 'sg', 'assetrequest'),
(8, 'sg', 'assignment'),
(9, 'sg', 'candidate'),
(10, 'sg', 'canteenitem'),
(11, 'sg', 'course'),
(12, 'sg', 'ebook'),
(13, 'sg', 'event'),
(14, 'sg', 'expense'),
(15, 'sg', 'facility'),
(16, 'sg', 'faculty'),
(17, 'sg', 'graduate'),
(18, 'sg', 'hostelroom'),
(19, 'sg', 'inventoryitem'),
(20, 'sg', 'lead'),
(21, 'sg', 'lesson'),
(22, 'sg', 'onlineclass'),
(23, 'sg', 'payroll'),
(24, 'sg', 'placement'),
(25, 'sg', 'post'),
(26, 'sg', 'purchase'),
(27, 'sg', 'role'),
(28, 'sg', 'rolepage'),
(29, 'sg', 'sale'),
(30, 'sg', 'socialpost'),
(31, 'sg', 'student'),
(32, 'sg', 'thesis'),
(33, 'sg', 'ticket'),
(34, 'sg', 'user');

-- --------------------------------------------------------

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE IF NOT EXISTS `django_migrations` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `app` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2026-12-19 07:13:10.182710'),
(2, 'contenttypes', '0002_remove_content_type_name', '2026-12-19 07:13:10.327219'),
(3, 'auth', '0001_initial', '2026-12-19 07:13:10.871601'),
(4, 'auth', '0002_alter_permission_name_max_length', '2026-12-19 07:13:10.929181'),
(5, 'auth', '0003_alter_user_email_max_length', '2026-12-19 07:13:10.935855'),
(6, 'auth', '0004_alter_user_username_opts', '2026-12-19 07:13:10.942593'),
(7, 'auth', '0005_alter_user_last_login_null', '2026-12-19 07:13:10.946945'),
(8, 'auth', '0006_require_contenttypes_0002', '2026-12-19 07:13:10.948686'),
(9, 'auth', '0007_alter_validators_add_error_messages', '2026-12-19 07:13:10.960749'),
(10, 'auth', '0008_alter_user_username_max_length', '2026-12-19 07:13:10.965340'),
(11, 'auth', '0009_alter_user_last_name_max_length', '2026-12-19 07:13:10.972084'),
(12, 'auth', '0010_alter_group_name_max_length', '2026-12-19 07:13:11.034870'),
(13, 'auth', '0011_update_proxy_permissions', '2026-12-19 07:13:11.054093'),
(14, 'auth', '0012_alter_user_first_name_max_length', '2026-12-19 07:13:11.057950');

-- --------------------------------------------------------

--
-- Table structure for table `documents`
--

DROP TABLE IF EXISTS `documents`;
CREATE TABLE IF NOT EXISTS `documents` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `category` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `stored` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `orig_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `mime` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `size` int UNSIGNED NOT NULL DEFAULT '0',
  `admin_only` tinyint(1) NOT NULL DEFAULT '0',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `doc_text`
--

DROP TABLE IF EXISTS `doc_text`;
CREATE TABLE IF NOT EXISTS `doc_text` (
  `doc_id` int UNSIGNED NOT NULL,
  `content` mediumtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `kind` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pdf',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`doc_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `ebooks`
--

DROP TABLE IF EXISTS `ebooks`;
CREATE TABLE IF NOT EXISTS `ebooks` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `author` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `category` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `url` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `esign_requests`
--

DROP TABLE IF EXISTS `esign_requests`;
CREATE TABLE IF NOT EXISTS `esign_requests` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `body` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `signer_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `signer_contact` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `token` char(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Pending',
  `signed_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `signature` mediumtext COLLATE utf8mb4_unicode_ci,
  `signed_at` datetime DEFAULT NULL,
  `signed_ip` varchar(45) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `body_hash` char(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `token` (`token`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `events`
--

DROP TABLE IF EXISTS `events`;
CREATE TABLE IF NOT EXISTS `events` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `event_date` date NOT NULL,
  `event_time` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `place` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `details` text COLLATE utf8mb4_unicode_ci,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `exams`
--

DROP TABLE IF EXISTS `exams`;
CREATE TABLE IF NOT EXISTS `exams` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `exam_date` date DEFAULT NULL,
  `max_score` decimal(6,2) NOT NULL DEFAULT '100.00',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `exams`
--

INSERT INTO `exams` (`id`, `name`, `grade`, `exam_date`, `max_score`, `created_at`) VALUES
(1, 'exam1', '', NULL, 100.00, '2026-12-17 10:31:17'),
(2, 'aaa', '', '2026-12-22', 100.00, '2026-12-22 17:57:33');

-- --------------------------------------------------------

--
-- Table structure for table `exam_windows`
--

DROP TABLE IF EXISTS `exam_windows`;
CREATE TABLE IF NOT EXISTS `exam_windows` (
  `quiz_id` int UNSIGNED NOT NULL,
  `opens_at` datetime NOT NULL,
  `closes_at` datetime NOT NULL,
  PRIMARY KEY (`quiz_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `expenses`
--

DROP TABLE IF EXISTS `expenses`;
CREATE TABLE IF NOT EXISTS `expenses` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `spent_on` date NOT NULL,
  `category` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Other',
  `description` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `paid_to` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_spent` (`spent_on`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `expenses`
--

INSERT INTO `expenses` (`id`, `spent_on`, `category`, `description`, `amount`, `paid_to`, `created_by`, `created_at`) VALUES
(1, '2026-12-23', 'Salaries', 'DECSAL', 20000.00, 'TECHERS', 'admin', '2026-12-23 08:41:16');

-- --------------------------------------------------------

--
-- Table structure for table `facilities`
--

DROP TABLE IF EXISTS `facilities`;
CREATE TABLE IF NOT EXISTS `facilities` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `kind` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Classroom',
  `capacity` int NOT NULL DEFAULT '0',
  `location` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(14) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Available',
  `notes` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `facilities`
--

INSERT INTO `facilities` (`id`, `name`, `kind`, `capacity`, `location`, `status`, `notes`, `created_by`, `created_at`) VALUES
(1, 'x', 'Classroom', 20, '4', 'Available', 'x', 'admin', '2026-12-19 10:24:51');

-- --------------------------------------------------------

--
-- Table structure for table `faculty`
--

DROP TABLE IF EXISTS `faculty`;
CREATE TABLE IF NOT EXISTS `faculty` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `full_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `subject` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `qualification` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `email` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `hired_on` date DEFAULT NULL,
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Active',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `fee_invoices`
--

DROP TABLE IF EXISTS `fee_invoices`;
CREATE TABLE IF NOT EXISTS `fee_invoices` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `structure_id` int UNSIGNED DEFAULT NULL,
  `title` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `due_date` date DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_student_structure` (`student_id`,`structure_id`),
  KEY `idx_invoice_due` (`due_date`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `fee_invoices`
--

INSERT INTO `fee_invoices` (`id`, `student_id`, `structure_id`, `title`, `amount`, `due_date`, `created_at`) VALUES
(1, 1, 1, 'second year', 200.00, '2026-12-22', '2026-12-17 13:16:36');

-- --------------------------------------------------------

--
-- Table structure for table `fee_payments`
--

DROP TABLE IF EXISTS `fee_payments`;
CREATE TABLE IF NOT EXISTS `fee_payments` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `method` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'cash',
  `reference` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `note` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `paid_at` datetime NOT NULL,
  `received_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `idx_student` (`student_id`),
  KEY `idx_pay_at` (`paid_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `fee_structures`
--

DROP TABLE IF EXISTS `fee_structures`;
CREATE TABLE IF NOT EXISTS `fee_structures` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `due_date` date DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `fee_structures`
--

INSERT INTO `fee_structures` (`id`, `name`, `amount`, `grade`, `due_date`, `created_at`) VALUES
(1, 'second year', 200.00, 'Grade 5', '2026-12-22', '2026-12-17 13:16:20');

-- --------------------------------------------------------

--
-- Table structure for table `forum_posts`
--

DROP TABLE IF EXISTS `forum_posts`;
CREATE TABLE IF NOT EXISTS `forum_posts` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `thread_id` int UNSIGNED NOT NULL,
  `body` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_thread` (`thread_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `forum_posts`
--

INSERT INTO `forum_posts` (`id`, `thread_id`, `body`, `created_by`, `created_at`) VALUES
(1, 1, 'dddddddddddddddddddddd', 'admin', '2026-12-24 14:55:27'),
(2, 1, 'how ?', 'admin', '2026-12-24 14:55:40'),
(3, 1, 'but my child is happy', 'admin', '2026-12-24 14:55:57');

-- --------------------------------------------------------

--
-- Table structure for table `forum_threads`
--

DROP TABLE IF EXISTS `forum_threads`;
CREATE TABLE IF NOT EXISTS `forum_threads` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `kind` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Community',
  `course` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `locked` tinyint(1) NOT NULL DEFAULT '0',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  `last_post_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_last` (`last_post_at`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `forum_threads`
--

INSERT INTO `forum_threads` (`id`, `title`, `kind`, `course`, `locked`, `created_by`, `created_at`, `last_post_at`) VALUES
(1, 'ddddddddddddddd', 'Course', 'ddddddddddddd', 0, 'admin', '2026-12-24 14:55:27', '2026-12-24 14:55:57');

-- --------------------------------------------------------

--
-- Table structure for table `fuel_logs`
--

DROP TABLE IF EXISTS `fuel_logs`;
CREATE TABLE IF NOT EXISTS `fuel_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `vehicle` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `litres` decimal(10,2) NOT NULL DEFAULT '0.00',
  `cost` decimal(14,2) NOT NULL DEFAULT '0.00',
  `filled_on` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `odometer` int NOT NULL DEFAULT '0',
  `created_by` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `gl_accounts`
--

DROP TABLE IF EXISTS `gl_accounts`;
CREATE TABLE IF NOT EXISTS `gl_accounts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `acct_type` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `active` tinyint NOT NULL DEFAULT '1',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=MyISAM AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `gl_accounts`
--

INSERT INTO `gl_accounts` (`id`, `code`, `name`, `acct_type`, `active`, `created_at`) VALUES
(2, '1010', 'Bank', 'Asset', 1, '2026-12-23 08:36:58'),
(3, '1100', 'Accounts receivable (school fees)', 'Asset', 1, '2026-12-23 08:36:58'),
(4, '1200', 'Inventory', 'Asset', 1, '2026-12-23 08:36:58'),
(5, '1500', 'Fixed assets', 'Asset', 1, '2026-12-23 08:36:58'),
(6, '2000', 'Accounts payable (suppliers)', 'Liability', 1, '2026-12-23 08:36:58'),
(7, '2100', 'Salaries payable', 'Liability', 1, '2026-12-23 08:36:58'),
(8, '3000', 'Owner capital', 'Equity', 1, '2026-12-23 08:36:58'),
(9, '4000', 'School fee income', 'Income', 1, '2026-12-23 08:36:58'),
(10, '4010', 'Store sales income', 'Income', 1, '2026-12-23 08:36:58'),
(11, '4020', 'Canteen income', 'Income', 1, '2026-12-23 08:36:58'),
(12, '4030', 'Transport fee income', 'Income', 1, '2026-12-23 08:36:58'),
(13, '4040', 'Hostel fee income', 'Income', 1, '2026-12-23 08:36:58'),
(14, '4900', 'Other income', 'Income', 1, '2026-12-23 08:36:58'),
(15, '5000', 'Salaries and wages', 'Expense', 1, '2026-12-23 08:36:58'),
(16, '5010', 'Supplies', 'Expense', 1, '2026-12-23 08:36:58'),
(17, '5020', 'Utilities', 'Expense', 1, '2026-12-23 08:36:58'),
(18, '5030', 'Maintenance', 'Expense', 1, '2026-12-23 08:36:58'),
(19, '5040', 'Transport running costs', 'Expense', 1, '2026-12-23 08:36:58'),
(20, '5900', 'Other expenses', 'Expense', 1, '2026-12-23 08:36:58');

-- --------------------------------------------------------

--
-- Table structure for table `graduates`
--

DROP TABLE IF EXISTS `graduates`;
CREATE TABLE IF NOT EXISTS `graduates` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `grad_year` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `programme` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `honours` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Eligible',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `guardians`
--

DROP TABLE IF EXISTS `guardians`;
CREATE TABLE IF NOT EXISTS `guardians` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `email` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `channel` enum('sms','email','both') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'sms',
  PRIMARY KEY (`id`),
  KEY `idx_guardian_student` (`student_id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `guardians`
--

INSERT INTO `guardians` (`id`, `student_id`, `name`, `phone`, `email`, `channel`) VALUES
(8, 2, 'Meron Alemu', '+251939633524', 'roberttsega@gmail.com', 'both'),
(11, 1, 'Tesfaye Bekele', '+251939633524', 'zekyos25@gmail.com', 'both'),
(13, 4, 'Robert', '+251777666024', 'zekyos29@gmail.com', 'both'),
(15, 3, 'zz', '+251777666024', 'zekyos29@gmail.com', 'both');

-- --------------------------------------------------------

--
-- Table structure for table `hostel_allocations`
--

DROP TABLE IF EXISTS `hostel_allocations`;
CREATE TABLE IF NOT EXISTS `hostel_allocations` (
  `student_id` int UNSIGNED NOT NULL,
  `room_id` int UNSIGNED NOT NULL,
  PRIMARY KEY (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `hostel_beds`
--

DROP TABLE IF EXISTS `hostel_beds`;
CREATE TABLE IF NOT EXISTS `hostel_beds` (
  `id` int NOT NULL AUTO_INCREMENT,
  `room_id` int NOT NULL,
  `bed_no` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `student_id` int DEFAULT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Free',
  `checked_in_on` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `checked_out_on` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_beds_room` (`room_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `hostel_beds_log`
--

DROP TABLE IF EXISTS `hostel_beds_log`;
CREATE TABLE IF NOT EXISTS `hostel_beds_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `bed_id` int NOT NULL,
  `student_id` int NOT NULL,
  `action` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action_on` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `by_user` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `hostel_rooms`
--

DROP TABLE IF EXISTS `hostel_rooms`;
CREATE TABLE IF NOT EXISTS `hostel_rooms` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `room` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `block` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `capacity` int NOT NULL DEFAULT '0',
  `occupants` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `fee` decimal(10,2) NOT NULL DEFAULT '0.00',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `integration_log`
--

DROP TABLE IF EXISTS `integration_log`;
CREATE TABLE IF NOT EXISTS `integration_log` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'test',
  `ok` tinyint(1) NOT NULL DEFAULT '0',
  `detail` varchar(300) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_intlog` (`name`,`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `inventory_items`
--

DROP TABLE IF EXISTS `inventory_items`;
CREATE TABLE IF NOT EXISTS `inventory_items` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `item` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `category` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `qty` int NOT NULL DEFAULT '0',
  `min_qty` int NOT NULL DEFAULT '0',
  `location` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `journal_entries`
--

DROP TABLE IF EXISTS `journal_entries`;
CREATE TABLE IF NOT EXISTS `journal_entries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `entry_no` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `jdate` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `memo` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `posted` tinyint NOT NULL DEFAULT '0',
  `posted_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `reversed_from` int DEFAULT NULL,
  `created_by` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `journal_entries`
--

INSERT INTO `journal_entries` (`id`, `entry_no`, `jdate`, `memo`, `posted`, `posted_at`, `reversed_from`, `created_by`, `created_at`) VALUES
(1, 'JE-261223-84509', '2026-12-23', '', 1, '2026-12-23 08:45:55', NULL, 'admin', '2026-12-23 08:45:09');

-- --------------------------------------------------------

--
-- Table structure for table `journal_lines`
--

DROP TABLE IF EXISTS `journal_lines`;
CREATE TABLE IF NOT EXISTS `journal_lines` (
  `id` int NOT NULL AUTO_INCREMENT,
  `entry_id` int NOT NULL,
  `account_id` int NOT NULL,
  `debit` decimal(14,2) NOT NULL DEFAULT '0.00',
  `credit` decimal(14,2) NOT NULL DEFAULT '0.00',
  PRIMARY KEY (`id`),
  KEY `idx_jl_entry` (`entry_id`),
  KEY `idx_jl_account` (`account_id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `journal_lines`
--

INSERT INTO `journal_lines` (`id`, `entry_id`, `account_id`, `debit`, `credit`) VALUES
(1, 1, 2, 0.00, 100000.00),
(2, 1, 7, 100000.00, 0.00);

-- --------------------------------------------------------

--
-- Table structure for table `leads`
--

DROP TABLE IF EXISTS `leads`;
CREATE TABLE IF NOT EXISTS `leads` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `full_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `source` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Walk-in',
  `interest` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `notes` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'New',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `leaves`
--

DROP TABLE IF EXISTS `leaves`;
CREATE TABLE IF NOT EXISTS `leaves` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `from_date` date NOT NULL,
  `to_date` date NOT NULL,
  `reason` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `approved_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_dates` (`from_date`,`to_date`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `leaves`
--

INSERT INTO `leaves` (`id`, `student_id`, `from_date`, `to_date`, `reason`, `approved_by`) VALUES
(1, 1, '2026-12-17', '2026-12-17', 'fff', 'admin');

-- --------------------------------------------------------

--
-- Table structure for table `leave_requests`
--

DROP TABLE IF EXISTS `leave_requests`;
CREATE TABLE IF NOT EXISTS `leave_requests` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `from_date` date NOT NULL,
  `to_date` date NOT NULL,
  `reason` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `requested_by` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `decided_by` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `lessons`
--

DROP TABLE IF EXISTS `lessons`;
CREATE TABLE IF NOT EXISTS `lessons` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `course` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `video_url` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `content` text COLLATE utf8mb4_unicode_ci,
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Draft',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `lessons`
--

INSERT INTO `lessons` (`id`, `title`, `course`, `grade`, `video_url`, `content`, `status`, `created_by`, `created_at`) VALUES
(1, 'qwder', 'we', '', 'qeq', '', 'Draft', 'admin', '2026-12-24 14:54:27');

-- --------------------------------------------------------

--
-- Table structure for table `login_history`
--

DROP TABLE IF EXISTS `login_history`;
CREATE TABLE IF NOT EXISTS `login_history` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ip` varchar(45) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `ok` tinyint(1) NOT NULL DEFAULT '1',
  `ua` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `lh_user` (`username`,`at`),
  KEY `idx_login_at` (`at`)
) ENGINE=InnoDB AUTO_INCREMENT=71 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `login_history`
--

INSERT INTO `login_history` (`id`, `username`, `ip`, `ok`, `ua`, `at`) VALUES
(1, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-19 13:22:32'),
(2, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-19 13:34:42'),
(3, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-19 13:51:42'),
(4, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-19 15:42:00'),
(5, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-19 15:42:32'),
(6, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-19 16:14:22'),
(7, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-21 13:23:55'),
(8, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-21 14:26:08'),
(9, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-21 15:52:30'),
(10, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 08:46:48'),
(11, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 08:59:30'),
(12, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 09:02:54'),
(13, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 09:04:51'),
(14, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 09:10:02'),
(15, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 09:22:45'),
(16, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 09:32:22'),
(17, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 09:57:01'),
(18, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 10:15:35'),
(19, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 10:21:55'),
(20, 'hrm', '127.0.0.1', 0, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:02:59'),
(21, 'hrm', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:03:07'),
(22, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:03:31'),
(23, 'hrm', '127.0.0.1', 0, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:35:07'),
(24, 'hrm', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:35:14'),
(25, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:37:12'),
(26, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:40:10'),
(27, 'hrm', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:41:15'),
(28, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:41:31'),
(29, 'hrm', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 11:54:07'),
(30, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:06:36'),
(31, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:09:22'),
(32, 'hrm', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:09:33'),
(33, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:10:13'),
(34, 'dir', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:11:58'),
(35, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:17:16'),
(36, 'dir', '127.0.0.1', 0, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:17:34'),
(37, 'dir', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:17:41'),
(38, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:18:09'),
(39, 'lib', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:26:00'),
(40, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:27:23'),
(41, 'admin', '127.0.0.1', 0, 'Werkzeug/3.1.9', '2026-12-22 13:41:42'),
(42, 'admin', '127.0.0.1', 0, 'Werkzeug/3.1.9', '2026-12-22 13:41:46'),
(43, 'admin', '127.0.0.1', 0, 'Werkzeug/3.1.9', '2026-12-22 13:41:50'),
(44, 'admin', '127.0.0.1', 0, 'Werkzeug/3.1.9', '2026-12-22 13:41:55'),
(45, 'admin', '127.0.0.1', 0, 'Werkzeug/3.1.9', '2026-12-22 13:42:03'),
(46, 'hrm', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:54:34'),
(47, 'lib', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 13:54:51'),
(48, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 14:11:19'),
(49, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 15:24:44'),
(50, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 16:27:42'),
(51, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 16:36:20'),
(52, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 16:47:18'),
(53, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 17:37:56'),
(54, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 17:42:36'),
(55, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 17:55:38'),
(56, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 18:07:49'),
(57, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 19:05:21'),
(58, 'admoin', '127.0.0.1', 0, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 19:25:08'),
(59, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 19:25:13'),
(60, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '2026-12-22 19:40:12'),
(61, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-23 08:01:07'),
(62, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-23 14:25:47'),
(63, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-24 08:35:21'),
(64, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-24 09:39:53'),
(65, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-24 10:54:04'),
(66, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-24 16:43:24'),
(67, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-24 16:54:58'),
(68, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-25 07:41:18'),
(69, 'admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-25 07:45:40'),
(70, 'Admin', '127.0.0.1', 1, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36', '2026-12-25 11:24:37');

-- --------------------------------------------------------

--
-- Table structure for table `marks`
--

DROP TABLE IF EXISTS `marks`;
CREATE TABLE IF NOT EXISTS `marks` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `exam_id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `subject` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `score` decimal(6,2) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_mark` (`exam_id`,`student_id`,`subject`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `marks`
--

INSERT INTO `marks` (`id`, `exam_id`, `student_id`, `subject`, `score`) VALUES
(1, 1, 1, 'mats', 100.00),
(2, 1, 2, 'mats', 100.00);

-- --------------------------------------------------------

--
-- Table structure for table `meal_accounts`
--

DROP TABLE IF EXISTS `meal_accounts`;
CREATE TABLE IF NOT EXISTS `meal_accounts` (
  `student_id` int NOT NULL,
  `balance` decimal(14,2) NOT NULL DEFAULT '0.00',
  `plan` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `updated_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`student_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `meal_transactions`
--

DROP TABLE IF EXISTS `meal_transactions`;
CREATE TABLE IF NOT EXISTS `meal_transactions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `amount` decimal(14,2) NOT NULL DEFAULT '0.00',
  `kind` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'topup',
  `ref` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `menus`
--

DROP TABLE IF EXISTS `menus`;
CREATE TABLE IF NOT EXISTS `menus` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `top_group` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `icon` varchar(8) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `sort` int UNSIGNED NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=44 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `menus`
--

INSERT INTO `menus` (`id`, `name`, `top_group`, `icon`, `sort`) VALUES
(1, 'Dashboard', 'Dashboard & Command Center', '▦', 1),
(2, 'Admissions & Enrollment', 'Admissions & Enrollment', '＋', 2),
(3, 'Student Management', 'Student & Parent Management', '◍', 3),
(4, 'Academic Management', 'Academic Management', '◇', 4),
(5, 'Timetable & Scheduling', 'Timetable & Attendance', '▤', 5),
(6, 'Attendance Management', 'Timetable & Attendance', '▤', 6),
(7, 'Examination & Assessment', 'Examination & Assessment', '✓', 7),
(8, 'Learning Management System', 'Learning Management System', '▶', 8),
(9, 'Library Management', 'Library & Research', '❑', 9),
(10, 'Finance & Student Fees', 'Finance, Accounting & Payroll', '₵', 10),
(11, 'Accounting Management', 'Finance, Accounting & Payroll', '₵', 11),
(12, 'Payroll & Human Resources', 'Finance, Accounting & Payroll', '₵', 12),
(13, 'Procurement & Purchasing', 'Procurement, Inventory & Assets', '▣', 13),
(14, 'Inventory & Stock Management', 'Procurement, Inventory & Assets', '▣', 14),
(15, 'Asset Management', 'Procurement, Inventory & Assets', '▣', 15),
(16, 'Transport Management', 'Campus, Hostel, Transport & Canteen', '⌂', 16),
(17, 'Hostel & Accommodation', 'Campus, Hostel, Transport & Canteen', '⌂', 17),
(18, 'Campus & Facility Management', 'Campus, Hostel, Transport & Canteen', '⌂', 18),
(19, 'Canteen & Point of Sale', 'Campus, Hostel, Transport & Canteen', '⌂', 19),
(20, 'School Accounting & Commercial Services', 'Campus, Hostel, Transport & Canteen', '⌂', 20),
(21, 'Parent Management', 'Student & Parent Management', '◍', 21),
(22, 'Communication & Notifications', 'Communication & Student Services', '✉', 22),
(23, 'Events & Activities', 'Communication & Student Services', '✉', 23),
(24, 'Documents & Records Management', 'Administration, Security, Reports & Governance', '◎', 24),
(25, 'Research & Thesis Management', 'Library & Research', '❑', 25),
(26, 'Student Services & Support', 'Communication & Student Services', '✉', 26),
(27, 'Alumni Management', 'Student & Parent Management', '◍', 27),
(28, 'Recruitment & Placement', 'Human Resources & Recruitment', '∞', 28),
(29, 'Digital Portals', 'Digital Portals & Integrations', '⚲', 29),
(30, 'Integrations & API Management', 'Digital Portals & Integrations', '⚲', 30),
(31, 'Workflow & Approval Management', 'Dashboard & Command Center', '▦', 31),
(32, 'Artificial Intelligence', 'Dashboard & Command Center', '▦', 32),
(33, 'Reports & Analytics', 'Administration, Security, Reports & Governance', '◎', 33),
(34, 'Business Intelligence & Executive Management', 'Dashboard & Command Center', '▦', 34),
(35, 'Data Governance & Management', 'Administration, Security, Reports & Governance', '◎', 35),
(36, 'Cybersecurity & Access Control', 'Administration, Security, Reports & Governance', '◎', 36),
(37, 'Backup & Disaster Recovery', 'Administration, Security, Reports & Governance', '◎', 37),
(38, 'System Administration', 'Administration, Security, Reports & Governance', '◎', 38),
(39, 'User & Account Management', 'Administration, Security, Reports & Governance', '◎', 39),
(40, 'Website & Content Management', 'Digital Portals & Integrations', '⚲', 40),
(41, 'Help & Support', 'Communication & Student Services', '✉', 41),
(42, 'Audit & Compliance', 'Administration, Security, Reports & Governance', '◎', 42),
(43, 'Admin', 'Administration, Security, Reports & Governance', '', 43);

-- --------------------------------------------------------

--
-- Table structure for table `menu_items`
--

DROP TABLE IF EXISTS `menu_items`;
CREATE TABLE IF NOT EXISTS `menu_items` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `menu_id` int UNSIGNED NOT NULL,
  `page` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `label` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `detail_of` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `admin_only` tinyint NOT NULL DEFAULT '0',
  `sort` int UNSIGNED NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `page` (`page`),
  KEY `idx_menu` (`menu_id`,`sort`)
) ENGINE=InnoDB AUTO_INCREMENT=138 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `menu_items`
--

INSERT INTO `menu_items` (`id`, `menu_id`, `page`, `label`, `detail_of`, `admin_only`, `sort`) VALUES
(1, 1, 'index.php', 'Index', '', 0, 1),
(2, 1, 'insights.php', 'Early warning', '', 0, 2),
(3, 1, 'kpi.php', 'KPI dashboard', '', 0, 3),
(4, 1, 'analytics.php', 'Analytics', '', 0, 4),
(5, 2, 'admissions.php', 'Admissions', '', 1, 1),
(6, 2, 'leads.php', 'Leads (CRM)', '', 0, 2),
(7, 2, 'apply.php', 'Apply', '', 0, 3),
(8, 3, 'students.php', 'Students', '', 0, 1),
(9, 3, 'student.php', 'Student', 'students.php', 0, 2),
(10, 3, 'cards.php', 'Cards', '', 0, 3),
(11, 3, 'discipline.php', 'Discipline', '', 0, 4),
(12, 3, 'scholarships.php', 'Scholarships', '', 0, 5),
(13, 4, 'courses.php', 'Courses', '', 0, 1),
(14, 4, 'batches.php', 'Batches', 'courses.php', 0, 2),
(15, 4, 'exams.php', 'Exams', '', 0, 3),
(16, 4, 'timetable.php', 'Timetable', '', 0, 4),
(17, 4, 'transcripts.php', 'Transcripts', '', 0, 5),
(18, 4, 'omr.php', 'OMR sheets', '', 0, 6),
(20, 5, 'rooms.php', 'Room allocation', '', 1, 2),
(21, 6, 'attendance.php', 'Attendance', '', 0, 1),
(22, 6, 'gate.php', 'Gate', '', 0, 2),
(23, 6, 'face.php', 'Face', '', 0, 3),
(24, 6, 'devices.php', 'Devices', '', 1, 4),
(26, 7, 'questionbank.php', 'Question bank', '', 0, 2),
(27, 7, 'online_exam.php', 'Online exams', '', 0, 3),
(30, 8, 'teach.php', 'My classes', '', 0, 1),
(31, 8, 'lessons.php', 'Lessons (LMS)', '', 0, 2),
(32, 8, 'assignments.php', 'Assignments', '', 0, 3),
(33, 8, 'annotate.php', 'Mark on work', '', 0, 4),
(34, 8, 'quizzes.php', 'Quizzes', '', 0, 5),
(35, 8, 'onlineclass.php', 'Online classes', '', 0, 6),
(36, 8, 'liveclass.php', 'Live class', '', 0, 7),
(37, 8, 'forum.php', 'Forums', '', 0, 8),
(38, 9, 'library.php', 'Library', '', 0, 1),
(39, 9, 'ebooks.php', 'Digital library', '', 0, 2),
(40, 9, 'inventory.php', 'Inventory', '', 0, 3),
(41, 10, 'fees.php', 'Fees', '', 1, 1),
(42, 10, 'receipt.php', 'Receipt', 'fees.php', 1, 2),
(44, 10, 'sales.php', 'Sales', '', 1, 4),
(45, 11, 'coa.php', 'Coa', '', 0, 1),
(46, 11, 'journal.php', 'Journal', '', 0, 2),
(47, 11, 'trialbalance.php', 'Trialbalance', '', 0, 3),
(48, 11, 'accounts.php', 'Accounts', '', 1, 4),
(49, 11, 'expenses.php', 'Expenses', '', 1, 5),
(50, 11, 'budgets.php', 'Budgets', '', 0, 6),
(51, 12, 'faculty.php', 'Faculty', '', 0, 1),
(52, 12, 'payroll.php', 'Payroll', '', 1, 2),
(53, 12, 'appraisals.php', 'Appraisals', '', 1, 3),
(54, 12, 'timesheets.php', 'Timesheets', '', 0, 4),
(55, 12, 'leave.php', 'Leave', '', 0, 5),
(56, 12, 'recruitment.php', 'Recruitment', '', 1, 6),
(57, 13, 'procurement.php', 'Procurement', '', 0, 1),
(58, 13, 'purchasing.php', 'Purchasing', '', 1, 2),
(60, 15, 'assets.php', 'Asset requests', '', 0, 1),
(61, 16, 'transport.php', 'Transport', '', 0, 1),
(62, 16, 'fleet.php', 'Fleet', '', 0, 2),
(63, 17, 'hostel.php', 'Hostel', '', 0, 1),
(64, 17, 'accommodation.php', 'Accommodation', '', 0, 2),
(65, 17, 'visitors.php', 'Visitors', '', 0, 3),
(67, 18, 'facilities.php', 'Facilities', '', 0, 2),
(68, 19, 'canteen.php', 'Canteen', '', 0, 1),
(69, 19, 'meal_accounts.php', 'Meal Accounts', '', 0, 2),
(70, 20, 'store.php', 'Store', '', 0, 1),
(71, 20, 'webstore.php', 'Webstore', '', 0, 2),
(72, 20, 'shop.php', 'Shop', '', 0, 3),
(74, 21, 'parent.php', 'Parent', '', 0, 1),
(75, 21, 'portal_admin.php', 'Student portal', '', 0, 2),
(76, 22, 'notices.php', 'Notices', '', 0, 1),
(77, 22, 'notifications.php', 'Notifications', '', 0, 2),
(78, 22, 'outbox.php', 'Outbox', '', 0, 3),
(79, 22, 'whatsapp.php', 'WhatsApp', '', 0, 4),
(80, 22, 'social.php', 'Social media', '', 0, 5),
(81, 22, 'posts.php', 'News and blog', '', 0, 6),
(82, 23, 'events.php', 'Events', '', 0, 1),
(83, 23, 'convocation.php', 'Convocation', '', 0, 2),
(84, 23, 'polls.php', 'Polls and surveys', '', 0, 3),
(85, 24, 'documents.php', 'Documents', '', 0, 1),
(86, 24, 'esign.php', 'E-signature', '', 0, 2),
(87, 24, 'studio.php', 'No-code studio', '', 1, 3),
(88, 25, 'thesis.php', 'Thesis', '', 0, 1),
(89, 26, 'helpdesk.php', 'Helpdesk', '', 0, 1),
(90, 26, 'ticket_board.php', 'Ticket Board', '', 0, 2),
(91, 26, 'appointments.php', 'Appointments', '', 0, 3),
(94, 27, 'campaigns.php', 'Email campaigns', '', 1, 1),
(95, 28, 'placement.php', 'Placement', '', 0, 1),
(96, 29, 'portal.php', 'Portal', '', 0, 1),
(99, 30, 'integrations.php', 'Integrations', '', 0, 1),
(100, 30, 'moodle.php', 'Moodle export', '', 0, 2),
(102, 31, 'approvals.php', 'Approvals', '', 0, 1),
(103, 32, 'assistant.php', 'AI assistant', '', 0, 1),
(104, 32, 'ai_intel.php', 'AI intelligence', '', 0, 2),
(105, 33, 'reports.php', 'Reports', '', 0, 1),
(106, 33, 'export_center.php', 'Export Center', '', 0, 2),
(110, 35, 'import.php', 'Import', '', 0, 1),
(112, 36, 'security.php', 'Security', '', 1, 1),
(113, 36, 'roles.php', 'Roles', '', 1, 2),
(115, 37, 'settings.php', 'Settings', '', 1, 1),
(117, 38, 'menu_map.php', 'Menu Map', '', 0, 2),
(118, 39, 'users.php', 'Users', '', 1, 1),
(120, 40, 'blog.php', 'Blog', '', 0, 1),
(136, 1, 'reportcard.php', 'Reportcard', 'exams.php', 0, 99);

-- --------------------------------------------------------

--
-- Table structure for table `nav_groups`
--

DROP TABLE IF EXISTS `nav_groups`;
CREATE TABLE IF NOT EXISTS `nav_groups` (
  `id` int NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `nav_groups`
--

INSERT INTO `nav_groups` (`id`, `name`) VALUES
(4, 'Academic Management'),
(15, 'Administration, Security, Reports & Governance'),
(2, 'Admissions & Enrollment'),
(11, 'Campus, Hostel, Transport & Canteen'),
(13, 'Communication & Student Services'),
(1, 'Dashboard & Command Center'),
(14, 'Digital Portals & Integrations'),
(6, 'Examination & Assessment'),
(9, 'Finance, Accounting & Payroll'),
(12, 'Human Resources & Recruitment'),
(7, 'Learning Management System'),
(8, 'Library & Research'),
(10, 'Procurement, Inventory & Assets'),
(3, 'Student & Parent Management'),
(5, 'Timetable & Attendance');

-- --------------------------------------------------------

--
-- Table structure for table `nav_menus`
--

DROP TABLE IF EXISTS `nav_menus`;
CREATE TABLE IF NOT EXISTS `nav_menus` (
  `id` int NOT NULL,
  `group_id` int NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  KEY `group_id` (`group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `nav_menus`
--

INSERT INTO `nav_menus` (`id`, `group_id`, `name`) VALUES
(1, 1, 'Dashboard'),
(2, 2, 'Admissions & Enrollment'),
(3, 3, 'Student Management'),
(4, 4, 'Academic Management'),
(5, 5, 'Timetable & Scheduling'),
(6, 5, 'Attendance Management'),
(7, 6, 'Examination & Assessment'),
(8, 7, 'Learning Management System'),
(9, 8, 'Library Management'),
(10, 9, 'Finance & Student Fees'),
(11, 9, 'Accounting Management'),
(12, 9, 'Payroll & Human Resources'),
(13, 10, 'Procurement & Purchasing'),
(14, 10, 'Inventory & Stock Management'),
(15, 10, 'Asset Management'),
(16, 11, 'Transport Management'),
(17, 11, 'Hostel & Accommodation'),
(18, 11, 'Campus & Facility Management'),
(19, 11, 'Canteen & Point of Sale'),
(20, 11, 'School Accounting & Commercial Services'),
(21, 3, 'Parent Management'),
(22, 13, 'Communication & Notifications'),
(23, 13, 'Events & Activities'),
(24, 15, 'Documents & Records Management'),
(25, 8, 'Research & Thesis Management'),
(26, 13, 'Student Services & Support'),
(27, 3, 'Alumni Management'),
(28, 12, 'Recruitment & Placement'),
(29, 14, 'Digital Portals'),
(30, 14, 'Mobile Application & Digital Services'),
(31, 14, 'Integrations & API Management'),
(32, 1, 'Workflow & Approval Management'),
(33, 1, 'Artificial Intelligence'),
(34, 15, 'Reports & Analytics'),
(35, 1, 'Business Intelligence & Executive Management'),
(36, 15, 'Data Governance & Management'),
(37, 15, 'Cybersecurity & Access Control'),
(38, 15, 'Backup & Disaster Recovery'),
(39, 15, 'System Administration'),
(40, 15, 'User & Account Management'),
(41, 14, 'Website & Content Management'),
(42, 13, 'Help & Support'),
(43, 15, 'Audit & Compliance'),
(44, 15, 'My Account');

-- --------------------------------------------------------

--
-- Table structure for table `nav_submenus`
--

DROP TABLE IF EXISTS `nav_submenus`;
CREATE TABLE IF NOT EXISTS `nav_submenus` (
  `id` int NOT NULL,
  `menu_id` int NOT NULL,
  `label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `page` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_submenu` (`menu_id`,`label`),
  KEY `page` (`page`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `nav_submenus`
--

INSERT INTO `nav_submenus` (`id`, `menu_id`, `label`, `page`) VALUES
(1, 1, 'Executive Dashboard', 'kpi.php'),
(2, 1, 'Academic Dashboard', 'insights.php'),
(3, 1, 'Finance Dashboard', 'accounts.php'),
(4, 1, 'HR Dashboard', 'faculty.php'),
(5, 1, 'Campus Dashboard', 'rooms.php'),
(6, 1, 'Student Dashboard', 'student.php'),
(7, 1, 'Parent Dashboard', 'parent.php'),
(8, 1, 'Teacher Dashboard', 'teach.php'),
(9, 1, 'Notifications', 'notifications.php'),
(10, 1, 'My Tasks', 'approvals.php'),
(11, 1, 'Quick Access', 'index.php'),
(12, 2, 'Admission Dashboard', 'insights.php'),
(13, 2, 'Online Applications', 'apply.php'),
(14, 2, 'New Applications', 'admissions.php'),
(15, 2, 'Application Review', 'admissions.php'),
(16, 2, 'Applicant Verification', 'admissions.php'),
(17, 2, 'Entrance Examinations', 'exams.php'),
(18, 2, 'Interviews', 'appointments.php'),
(19, 2, 'Admission Approvals', 'approvals.php'),
(20, 2, 'Admission Offers', 'admissions.php'),
(21, 2, 'Enrollment', 'admissions.php'),
(22, 2, 'Re-Enrollment', 'admissions.php'),
(23, 2, 'Waiting List', 'admissions.php'),
(24, 2, 'Admission Reports', 'reports.php'),
(25, 3, 'Student Dashboard', 'insights.php'),
(26, 3, 'Student Registration', 'students.php'),
(27, 3, 'Student Directory', 'students.php'),
(28, 3, 'Student Profiles', 'student.php'),
(29, 3, 'Student Documents', 'documents.php'),
(30, 3, 'Student ID Cards', 'cards.php'),
(31, 3, 'Student Categories', 'students.php'),
(32, 3, 'Student Transfers', 'students.php'),
(33, 3, 'Student Promotion', 'students.php'),
(34, 3, 'Student Withdrawals', 'students.php'),
(35, 3, 'Student Disciplinary Records', 'discipline.php'),
(36, 3, 'Student Health Records', 'student.php'),
(37, 3, 'Student Guardians', 'students.php'),
(38, 3, 'Student History', 'student.php'),
(39, 3, 'Alumni Records', 'campaigns.php'),
(40, 4, 'Academic Dashboard', 'insights.php'),
(41, 4, 'Academic Years', 'settings.php'),
(42, 4, 'Semesters / Terms', 'settings.php'),
(43, 4, 'Faculties', 'faculty.php'),
(44, 4, 'Schools', 'settings.php'),
(45, 4, 'Departments', 'faculty.php'),
(46, 4, 'Programs', 'courses.php'),
(47, 4, 'Courses', 'courses.php'),
(48, 4, 'Subjects', 'courses.php'),
(49, 4, 'Classes', 'batches.php'),
(50, 4, 'Sections', 'batches.php'),
(51, 4, 'Class Assignments', 'batches.php'),
(52, 4, 'Course Registration', 'courses.php'),
(53, 4, 'Curriculum Management', 'courses.php'),
(54, 4, 'Credit Management', 'courses.php'),
(55, 4, 'Academic Calendar', 'events.php'),
(56, 4, 'Academic Regulations', 'documents.php'),
(57, 4, 'Academic Reports', 'reports.php'),
(58, 5, 'Timetable Dashboard', 'timetable.php'),
(59, 5, 'Class Timetables', 'timetable.php'),
(60, 5, 'Teacher Timetables', 'timetable.php'),
(61, 5, 'Student Timetables', 'timetable.php'),
(62, 5, 'Examination Timetables', 'exams.php'),
(63, 5, 'Room Scheduling', 'rooms.php'),
(64, 5, 'Laboratory Scheduling', 'rooms.php'),
(65, 5, 'Timetable Generator', 'timetable.php'),
(66, 5, 'Conflict Management', 'timetable.php'),
(67, 5, 'Substitution Management', 'timetable.php'),
(68, 5, 'Scheduling Reports', 'reports.php'),
(69, 6, 'Attendance Dashboard', 'insights.php'),
(70, 6, 'Student Attendance', 'attendance.php'),
(71, 6, 'Staff Attendance', 'timesheets.php'),
(72, 6, 'Teacher Attendance', 'timesheets.php'),
(73, 6, 'Biometric Attendance', 'devices.php'),
(74, 6, 'Face Recognition Attendance', 'face.php'),
(75, 6, 'QR Code Attendance', 'gate.php'),
(76, 6, 'Manual Attendance', 'attendance.php'),
(77, 6, 'Attendance Corrections', 'attendance.php'),
(78, 6, 'Absence Management', 'attendance.php'),
(79, 6, 'Late Arrivals', 'attendance.php'),
(80, 6, 'Attendance Alerts', 'notifications.php'),
(81, 6, 'Attendance Reports', 'reports.php'),
(82, 7, 'Examination Dashboard', 'exams.php'),
(83, 7, 'Examination Types', 'exams.php'),
(84, 7, 'Examination Scheduling', 'exams.php'),
(85, 7, 'Examination Registration', 'exams.php'),
(86, 7, 'Question Bank', 'questionbank.php'),
(87, 7, 'Question Paper Management', 'omr.php'),
(88, 7, 'Online Examinations', 'online_exam.php'),
(89, 7, 'Examination Rooms', 'rooms.php'),
(90, 7, 'Invigilation Management', 'exams.php'),
(91, 7, 'Mark Entry', 'exams.php'),
(92, 7, 'Grading System', 'exams.php'),
(93, 7, 'Grade Moderation', 'exams.php'),
(94, 7, 'Result Processing', 'exams.php'),
(95, 7, 'Result Approval', 'approvals.php'),
(96, 7, 'Result Publication', 'reportcard.php'),
(97, 7, 'Re-Examinations', 'exams.php'),
(98, 7, 'Grade Appeals', 'helpdesk.php'),
(99, 7, 'GPA / CGPA', 'transcripts.php'),
(100, 7, 'Transcripts', 'transcripts.php'),
(101, 7, 'Certificates', 'esign.php'),
(102, 7, 'Examination Reports', 'reports.php'),
(103, 8, 'LMS Dashboard', 'teach.php'),
(104, 8, 'Courses', 'courses.php'),
(105, 8, 'Course Materials', 'lessons.php'),
(106, 8, 'Learning Resources', 'lessons.php'),
(107, 8, 'Lessons', 'lessons.php'),
(108, 8, 'Assignments', 'assignments.php'),
(109, 8, 'Assignment Submission', 'assignments.php'),
(110, 8, 'Assignment Annotation', 'annotate.php'),
(111, 8, 'Quizzes', 'quizzes.php'),
(112, 8, 'Online Classes', 'onlineclass.php'),
(113, 8, 'Course Discussions', 'forum.php'),
(114, 8, 'Student Progress', 'insights.php'),
(115, 8, 'Moodle Integration', 'moodle.php'),
(116, 8, 'Learning Analytics', 'analytics.php'),
(117, 9, 'Library Dashboard', 'library.php'),
(118, 9, 'Book Categories', 'library.php'),
(119, 9, 'Book Catalog', 'library.php'),
(120, 9, 'Book Registration', 'library.php'),
(121, 9, 'Authors', 'library.php'),
(122, 9, 'Publishers', 'library.php'),
(123, 9, 'Book Copies', 'library.php'),
(124, 9, 'Book Issues', 'library.php'),
(125, 9, 'Book Returns', 'library.php'),
(126, 9, 'Renewals', 'library.php'),
(127, 9, 'Reservations', 'library.php'),
(128, 9, 'Overdue Books', 'library.php'),
(129, 9, 'Fines & Penalties', 'fees.php'),
(130, 9, 'Digital Library', 'ebooks.php'),
(131, 9, 'E-Books', 'ebooks.php'),
(132, 9, 'Library Members', 'library.php'),
(133, 9, 'Library Inventory', 'inventory.php'),
(134, 9, 'Library Reports', 'reports.php'),
(135, 10, 'Finance Dashboard', 'accounts.php'),
(136, 10, 'Fee Structures', 'fees.php'),
(137, 10, 'Fee Categories', 'fees.php'),
(138, 10, 'Student Fee Assignments', 'fees.php'),
(139, 10, 'Fee Invoices', 'fees.php'),
(140, 10, 'Student Payments', 'fees.php'),
(141, 10, 'Payment Receipts', 'receipt.php'),
(142, 10, 'Outstanding Balances', 'fees.php'),
(143, 10, 'Installment Plans', 'fees.php'),
(144, 10, 'Scholarships', 'scholarships.php'),
(145, 10, 'Discounts', 'fees.php'),
(146, 10, 'Penalties', 'fees.php'),
(147, 10, 'Refunds', 'fees.php'),
(148, 10, 'Payment Verification', 'fees.php'),
(149, 10, 'Online Payments', 'parent.php'),
(150, 10, 'Parent Payments', 'parent.php'),
(151, 10, 'Fee Collection Reports', 'reports.php'),
(152, 11, 'Accounting Dashboard', 'accounts.php'),
(153, 11, 'Chart of Accounts', 'coa.php'),
(154, 11, 'General Ledger', 'trialbalance.php'),
(155, 11, 'Journal Entries', 'journal.php'),
(156, 11, 'Accounts Receivable', 'accounts.php'),
(157, 11, 'Accounts Payable', 'purchasing.php'),
(158, 11, 'Cash Management', 'accounts.php'),
(159, 11, 'Bank Accounts', 'accounts.php'),
(160, 11, 'Bank Reconciliation', 'accounts.php'),
(161, 11, 'Income', 'trialbalance.php'),
(162, 11, 'Expenses', 'expenses.php'),
(163, 11, 'Budgets', 'budgets.php'),
(164, 11, 'Cost Centers', 'accounts.php'),
(165, 11, 'Financial Periods', 'accounts.php'),
(166, 11, 'Period Closing', 'accounts.php'),
(167, 11, 'Trial Balance', 'trialbalance.php'),
(168, 11, 'Balance Sheet', 'trialbalance.php'),
(169, 11, 'Profit & Loss', 'trialbalance.php'),
(170, 11, 'Cash Flow Statement', 'accounts.php'),
(171, 11, 'Financial Audit', 'security.php'),
(172, 11, 'Accounting Reports', 'reports.php'),
(173, 12, 'HR Dashboard', 'faculty.php'),
(174, 12, 'Employee Registration', 'faculty.php'),
(175, 12, 'Employee Directory', 'faculty.php'),
(176, 12, 'Employee Profiles', 'faculty.php'),
(177, 12, 'Departments', 'faculty.php'),
(178, 12, 'Positions', 'faculty.php'),
(179, 12, 'Employment Contracts', 'faculty.php'),
(180, 12, 'Recruitment', 'recruitment.php'),
(181, 12, 'Job Vacancies', 'recruitment.php'),
(182, 12, 'Applications', 'recruitment.php'),
(183, 12, 'Interviews', 'recruitment.php'),
(184, 12, 'Employee Attendance', 'timesheets.php'),
(185, 12, 'Leave Management', 'leave.php'),
(186, 12, 'Leave Approvals', 'approvals.php'),
(187, 12, 'Payroll', 'payroll.php'),
(188, 12, 'Salary Structures', 'payroll.php'),
(189, 12, 'Allowances', 'payroll.php'),
(190, 12, 'Deductions', 'payroll.php'),
(191, 12, 'Tax Management', 'payroll.php'),
(192, 12, 'Payslips', 'payroll.php'),
(193, 12, 'Staff Appraisals', 'appraisals.php'),
(194, 12, 'Training & Development', 'faculty.php'),
(195, 12, 'Employee Disciplinary Records', 'discipline.php'),
(196, 12, 'Employee Documents', 'documents.php'),
(197, 12, 'Staff Exit Management', 'faculty.php'),
(198, 12, 'HR Reports', 'reports.php'),
(199, 13, 'Procurement Dashboard', 'purchasing.php'),
(200, 13, 'Purchase Requests', 'procurement.php'),
(201, 13, 'Request Approvals', 'procurement.php'),
(202, 13, 'Suppliers', 'procurement.php'),
(203, 13, 'Supplier Registration', 'purchasing.php'),
(204, 13, 'Request for Quotations', 'purchasing.php'),
(205, 13, 'Quotations', 'purchasing.php'),
(206, 13, 'Tender Management', 'purchasing.php'),
(207, 13, 'Purchase Orders', 'procurement.php'),
(208, 13, 'Goods Received', 'procurement.php'),
(209, 13, 'Supplier Invoices', 'purchasing.php'),
(210, 13, 'Purchase Returns', 'purchasing.php'),
(211, 13, 'Contract Management', 'documents.php'),
(212, 13, 'Procurement Approvals', 'procurement.php'),
(213, 13, 'Procurement Reports', 'procurement.php'),
(214, 14, 'Inventory Dashboard', 'inventory.php'),
(215, 14, 'Item Categories', 'inventory.php'),
(216, 14, 'Items & Products', 'inventory.php'),
(217, 14, 'Warehouses', 'inventory.php'),
(218, 14, 'Stock Registration', 'inventory.php'),
(219, 14, 'Stock In', 'inventory.php'),
(220, 14, 'Stock Out', 'inventory.php'),
(221, 14, 'Stock Transfers', 'inventory.php'),
(222, 14, 'Stock Adjustments', 'inventory.php'),
(223, 14, 'Stock Reservations', 'inventory.php'),
(224, 14, 'Reorder Management', 'inventory.php'),
(225, 14, 'Stock Alerts', 'notifications.php'),
(226, 14, 'Stock Audits', 'inventory.php'),
(227, 14, 'Stock Valuation', 'inventory.php'),
(228, 14, 'Inventory Reports', 'reports.php'),
(229, 15, 'Asset Dashboard', 'assets.php'),
(230, 15, 'Asset Registration', 'assets.php'),
(231, 15, 'Asset Categories', 'assets.php'),
(232, 15, 'Asset Allocation', 'assets.php'),
(233, 15, 'Asset Requests', 'assets.php'),
(234, 15, 'Asset Approvals', 'approvals.php'),
(235, 15, 'Asset Transfers', 'assets.php'),
(236, 15, 'Asset Maintenance', 'assets.php'),
(237, 15, 'Asset Depreciation', 'assets.php'),
(238, 15, 'Asset Disposal', 'assets.php'),
(239, 15, 'Asset Verification', 'assets.php'),
(240, 15, 'Asset History', 'assets.php'),
(241, 15, 'Asset Reports', 'reports.php'),
(242, 16, 'Transport Dashboard', 'transport.php'),
(243, 16, 'Vehicles', 'fleet.php'),
(244, 16, 'Drivers', 'fleet.php'),
(245, 16, 'Transport Staff', 'fleet.php'),
(246, 16, 'Routes', 'transport.php'),
(247, 16, 'Bus Stops', 'transport.php'),
(248, 16, 'Student Assignments', 'transport.php'),
(249, 16, 'Transport Fees', 'fees.php'),
(250, 16, 'Vehicle Maintenance', 'fleet.php'),
(251, 16, 'Fuel Management', 'fleet.php'),
(252, 16, 'GPS Tracking', 'fleet.php'),
(253, 16, 'Transport Requests', 'approvals.php'),
(254, 16, 'Transport Notifications', 'notifications.php'),
(255, 16, 'Transport Reports', 'reports.php'),
(256, 17, 'Hostel Dashboard', 'hostel.php'),
(257, 17, 'Hostels', 'hostel.php'),
(258, 17, 'Buildings', 'facilities.php'),
(259, 17, 'Floors', 'facilities.php'),
(260, 17, 'Rooms', 'rooms.php'),
(261, 17, 'Beds', 'accommodation.php'),
(262, 17, 'Room Allocation', 'accommodation.php'),
(263, 17, 'Student Accommodation', 'accommodation.php'),
(264, 17, 'Hostel Applications', 'accommodation.php'),
(265, 17, 'Check-In', 'accommodation.php'),
(266, 17, 'Check-Out', 'accommodation.php'),
(267, 17, 'Hostel Fees', 'fees.php'),
(268, 17, 'Hostel Maintenance', 'facilities.php'),
(269, 17, 'Hostel Complaints', 'helpdesk.php'),
(270, 17, 'Visitor Records', 'visitors.php'),
(271, 17, 'Hostel Reports', 'reports.php'),
(272, 18, 'Campus Dashboard', 'rooms.php'),
(273, 18, 'Campuses', 'settings.php'),
(274, 18, 'Buildings', 'facilities.php'),
(275, 18, 'Classrooms', 'rooms.php'),
(276, 18, 'Laboratories', 'rooms.php'),
(277, 18, 'Offices', 'rooms.php'),
(278, 18, 'Facilities', 'facilities.php'),
(279, 18, 'Room Bookings', 'rooms.php'),
(280, 18, 'Maintenance Requests', 'facilities.php'),
(281, 18, 'Maintenance Scheduling', 'facilities.php'),
(282, 18, 'Work Orders', 'facilities.php'),
(283, 18, 'Utilities', 'expenses.php'),
(284, 18, 'Energy Management', 'facilities.php'),
(285, 18, 'Cleaning Management', 'facilities.php'),
(286, 18, 'Safety Management', 'facilities.php'),
(287, 18, 'Facility Reports', 'reports.php'),
(288, 19, 'Canteen Dashboard', 'canteen.php'),
(289, 19, 'Food Categories', 'canteen.php'),
(290, 19, 'Menu Management', 'canteen.php'),
(291, 19, 'Products', 'shop.php'),
(292, 19, 'POS Terminal', 'canteen.php'),
(293, 19, 'Sales', 'sales.php'),
(294, 19, 'Orders', 'canteen.php'),
(295, 19, 'Student Meal Accounts', 'meal_accounts.php'),
(296, 19, 'Meal Plans', 'meal_accounts.php'),
(297, 19, 'Payments', 'meal_accounts.php'),
(298, 19, 'Kitchen Inventory', 'inventory.php'),
(299, 19, 'Suppliers', 'purchasing.php'),
(300, 19, 'Stock Management', 'inventory.php'),
(301, 19, 'Daily Sales', 'sales.php'),
(302, 19, 'Canteen Reports', 'reports.php'),
(303, 20, 'Commercial Dashboard', 'sales.php'),
(304, 20, 'E-Commerce', 'store.php'),
(305, 20, 'Online Store', 'webstore.php'),
(306, 20, 'Product Catalog', 'store.php'),
(307, 20, 'Shopping Cart', 'webstore.php'),
(308, 20, 'Customer Management', 'shop.php'),
(309, 20, 'Sales Orders', 'store.php'),
(310, 20, 'Invoices', 'sales.php'),
(311, 20, 'Payment Processing', 'store.php'),
(312, 20, 'Returns & Refunds', 'store.php'),
(313, 20, 'Discounts & Promotions', 'store.php'),
(314, 20, 'Sales Reports', 'store.php'),
(315, 21, 'Parent Dashboard', 'parent.php'),
(316, 21, 'Parent Registration', 'users.php'),
(317, 21, 'Parent Directory', 'users.php'),
(318, 21, 'Parent Profiles', 'users.php'),
(319, 21, 'Parent-Student Linking', 'students.php'),
(320, 21, 'Parent Portal', 'portal.php'),
(321, 21, 'Student Progress', 'reportcard.php'),
(322, 21, 'Attendance Monitoring', 'attendance.php'),
(323, 21, 'Fee Monitoring', 'fees.php'),
(324, 21, 'Payment History', 'receipt.php'),
(325, 21, 'Parent Messages', 'notifications.php'),
(326, 21, 'Parent Meetings', 'appointments.php'),
(327, 21, 'Parent Complaints', 'helpdesk.php'),
(328, 21, 'Parent Notifications', 'notifications.php'),
(329, 22, 'Communication Dashboard', 'notifications.php'),
(330, 22, 'Announcements', 'notices.php'),
(331, 22, 'Notice Board', 'notices.php'),
(332, 22, 'Internal Messaging', 'notifications.php'),
(333, 22, 'Email Management', 'outbox.php'),
(334, 22, 'SMS Management', 'outbox.php'),
(335, 22, 'WhatsApp Integration', 'whatsapp.php'),
(336, 22, 'Push Notifications', 'notifications.php'),
(337, 22, 'Bulk Messaging', 'campaigns.php'),
(338, 22, 'Email Marketing', 'campaigns.php'),
(339, 22, 'Communication Templates', 'notices.php'),
(340, 22, 'Notification Rules', 'settings.php'),
(341, 22, 'Delivery Reports', 'outbox.php'),
(342, 23, 'Events Dashboard', 'events.php'),
(343, 23, 'Event Calendar', 'events.php'),
(344, 23, 'Event Registration', 'events.php'),
(345, 23, 'Academic Events', 'events.php'),
(346, 23, 'Student Activities', 'events.php'),
(347, 23, 'Sports Activities', 'events.php'),
(348, 23, 'Competitions', 'events.php'),
(349, 23, 'Meetings', 'appointments.php'),
(350, 23, 'Workshops', 'events.php'),
(351, 23, 'Seminars', 'events.php'),
(352, 23, 'Convocation', 'convocation.php'),
(353, 23, 'Event Attendance', 'events.php'),
(354, 23, 'Event Reports', 'reports.php'),
(355, 24, 'Document Dashboard', 'documents.php'),
(356, 24, 'Document Repository', 'documents.php'),
(357, 24, 'Document Categories', 'documents.php'),
(358, 24, 'Document Uploads', 'documents.php'),
(359, 24, 'Document Verification', 'esign.php'),
(360, 24, 'Document Approvals', 'approvals.php'),
(361, 24, 'Digital Signatures', 'esign.php'),
(362, 24, 'Document Templates', 'documents.php'),
(363, 24, 'Certificates', 'esign.php'),
(364, 24, 'Student Records', 'student.php'),
(365, 24, 'Employee Records', 'faculty.php'),
(366, 24, 'Thesis Documents', 'thesis.php'),
(367, 24, 'Document Archives', 'documents.php'),
(368, 24, 'Document Retention', 'documents.php'),
(369, 24, 'Document Reports', 'reports.php'),
(370, 25, 'Research Dashboard', 'thesis.php'),
(371, 25, 'Research Projects', 'thesis.php'),
(372, 25, 'Thesis Registration', 'thesis.php'),
(373, 25, 'Research Proposals', 'thesis.php'),
(374, 25, 'Supervisors', 'faculty.php'),
(375, 25, 'Research Topics', 'thesis.php'),
(376, 25, 'Thesis Submission', 'thesis.php'),
(377, 25, 'Thesis Review', 'thesis.php'),
(378, 25, 'Plagiarism Review', 'thesis.php'),
(379, 25, 'Defense Scheduling', 'appointments.php'),
(380, 25, 'Examination Committees', 'faculty.php'),
(381, 25, 'Research Publications', 'blog.php'),
(382, 25, 'Research Approvals', 'approvals.php'),
(383, 25, 'Research Reports', 'reports.php'),
(384, 26, 'Student Services Dashboard', 'helpdesk.php'),
(385, 26, 'Helpdesk', 'helpdesk.php'),
(386, 26, 'Support Tickets', 'ticket_board.php'),
(387, 26, 'Student Counseling', 'appointments.php'),
(388, 26, 'Appointments', 'appointments.php'),
(389, 26, 'Grievances', 'ticket_board.php'),
(390, 26, 'Complaints', 'ticket_board.php'),
(391, 26, 'Disciplinary Cases', 'discipline.php'),
(392, 26, 'Student Welfare', 'scholarships.php'),
(393, 26, 'Career Guidance', 'placement.php'),
(394, 26, 'Placement Services', 'placement.php'),
(395, 26, 'Internship Management', 'placement.php'),
(396, 26, 'Surveys', 'polls.php'),
(397, 26, 'Polls', 'polls.php'),
(398, 26, 'Community Forums', 'forum.php'),
(399, 27, 'Alumni Dashboard', 'campaigns.php'),
(400, 27, 'Alumni Registration', 'campaigns.php'),
(401, 27, 'Alumni Directory', 'campaigns.php'),
(402, 27, 'Alumni Profiles', 'campaigns.php'),
(403, 27, 'Alumni Events', 'events.php'),
(404, 27, 'Alumni Communication', 'campaigns.php'),
(405, 27, 'Alumni Contributions', 'sales.php'),
(406, 27, 'Alumni Donations', 'sales.php'),
(407, 27, 'Alumni Networking', 'social.php'),
(408, 27, 'Alumni Reports', 'reports.php'),
(409, 28, 'Recruitment Dashboard', 'placement.php'),
(410, 28, 'Job Opportunities', 'placement.php'),
(411, 28, 'Employer Management', 'placement.php'),
(412, 28, 'Student Applications', 'placement.php'),
(413, 28, 'Graduate Profiles', 'placement.php'),
(414, 28, 'Internship Opportunities', 'placement.php'),
(415, 28, 'Placement Applications', 'placement.php'),
(416, 28, 'Interview Scheduling', 'appointments.php'),
(417, 28, 'Employer Feedback', 'placement.php'),
(418, 28, 'Placement Tracking', 'placement.php'),
(419, 28, 'Employment Reports', 'reports.php'),
(420, 29, 'Student Portal', 'portal.php'),
(421, 29, 'Parent Portal', 'parent.php'),
(422, 29, 'Teacher Portal', 'teach.php'),
(423, 29, 'Employee Portal', 'teach.php'),
(424, 29, 'Applicant Portal', 'apply.php'),
(425, 29, 'Alumni Portal', 'social.php'),
(426, 29, 'Supplier Portal', 'purchasing.php'),
(427, 29, 'Partner Portal', 'purchasing.php'),
(428, 29, 'Management Portal', 'kpi.php'),
(429, 29, 'Self-Service Portal', 'portal.php'),
(430, 29, 'Portal Access Management', 'portal_admin.php'),
(431, 30, 'Mobile Dashboard', 'settings.php'),
(432, 30, 'Mobile Users', 'users.php'),
(433, 30, 'Mobile App Settings', 'settings.php'),
(434, 30, 'Device Management', 'devices.php'),
(435, 30, 'Push Notification Settings', 'settings.php'),
(436, 30, 'Mobile Attendance', 'attendance.php'),
(437, 30, 'Mobile Payments', 'parent.php'),
(438, 30, 'Mobile Learning', 'teach.php'),
(439, 30, 'Mobile Documents', 'documents.php'),
(440, 30, 'Mobile Service Requests', 'helpdesk.php'),
(441, 30, 'Offline Synchronization', 'devices.php'),
(442, 30, 'Mobile Analytics', 'analytics.php'),
(443, 31, 'Integration Dashboard', 'integrations.php'),
(444, 31, 'API Management', 'integrations.php'),
(445, 31, 'API Credentials', 'security.php'),
(446, 31, 'API Documentation', 'integrations.php'),
(447, 31, 'Webhooks', 'integrations.php'),
(448, 31, 'Moodle Integration', 'moodle.php'),
(449, 31, 'BigBlueButton', 'integrations.php'),
(450, 31, 'Zoom', 'integrations.php'),
(451, 31, 'Google Meet', 'integrations.php'),
(452, 31, 'Microsoft Teams', 'integrations.php'),
(453, 31, 'WhatsApp Business', 'whatsapp.php'),
(454, 31, 'Email Integration', 'campaigns.php'),
(455, 31, 'SMS Gateway', 'notifications.php'),
(456, 31, 'Payment Gateway', 'sales.php'),
(457, 31, 'Bank Integration', 'accounts.php'),
(458, 31, 'Social Media Integration', 'social.php'),
(459, 31, 'Third-Party Applications', 'integrations.php'),
(460, 31, 'Integration Logs', 'integrations.php'),
(461, 31, 'Integration Monitoring', 'integrations.php'),
(462, 32, 'Workflow Dashboard', 'approvals.php'),
(463, 32, 'Workflow Designer', 'approvals.php'),
(464, 32, 'Workflow Templates', 'approvals.php'),
(465, 32, 'Approval Rules', 'approvals.php'),
(466, 32, 'Approval Requests', 'approvals.php'),
(467, 32, 'Pending Approvals', 'approvals.php'),
(468, 32, 'Delegated Approvals', 'approvals.php'),
(469, 32, 'Workflow Tasks', 'approvals.php'),
(470, 32, 'Escalations', 'approvals.php'),
(471, 32, 'Service Level Agreements', 'settings.php'),
(472, 32, 'Workflow History', 'approvals.php'),
(473, 32, 'Workflow Reports', 'reports.php'),
(474, 33, 'AI Dashboard', 'ai_intel.php'),
(475, 33, 'AI Assistant', 'assistant.php'),
(476, 33, 'AI Chatbot', 'assistant.php'),
(477, 33, 'Academic AI', 'ai_intel.php'),
(478, 33, 'Student Performance Prediction', 'ai_intel.php'),
(479, 33, 'Examination Question Generation', 'questionbank.php'),
(480, 33, 'Assignment Assistance', 'assistant.php'),
(481, 33, 'Financial Intelligence', 'ai_intel.php'),
(482, 33, 'HR Intelligence', 'ai_intel.php'),
(483, 33, 'Timetable Optimization', 'timetable.php'),
(484, 33, 'Predictive Analytics', 'ai_intel.php'),
(485, 33, 'Document Intelligence', 'ai_intel.php'),
(486, 33, 'OCR Processing', 'ai_intel.php'),
(487, 33, 'AI Recommendations', 'ai_intel.php'),
(488, 33, 'AI Model Management', 'assistant.php'),
(489, 33, 'AI Usage & Cost Monitoring', 'assistant.php'),
(490, 34, 'Reports Dashboard', 'reports.php'),
(491, 34, 'Academic Reports', 'reports.php'),
(492, 34, 'Student Reports', 'reports.php'),
(493, 34, 'Admission Reports', 'reports.php'),
(494, 34, 'Attendance Reports', 'reports.php'),
(495, 34, 'Examination Reports', 'reports.php'),
(496, 34, 'Finance Reports', 'reports.php'),
(497, 34, 'Accounting Reports', 'reports.php'),
(498, 34, 'Payroll Reports', 'reports.php'),
(499, 34, 'HR Reports', 'reports.php'),
(500, 34, 'Procurement Reports', 'procurement.php'),
(501, 34, 'Inventory Reports', 'reports.php'),
(502, 34, 'Asset Reports', 'reports.php'),
(503, 34, 'Library Reports', 'reports.php'),
(504, 34, 'Transport Reports', 'reports.php'),
(505, 34, 'Hostel Reports', 'reports.php'),
(506, 34, 'Canteen Reports', 'reports.php'),
(507, 34, 'Parent Reports', 'reports.php'),
(508, 34, 'Alumni Reports', 'reports.php'),
(509, 34, 'Custom Report Builder', 'export_center.php'),
(510, 34, 'Scheduled Reports', 'reports.php'),
(511, 34, 'Export Center', 'export_center.php'),
(512, 35, 'Executive Command Center', 'kpi.php'),
(513, 35, 'Institutional KPIs', 'kpi.php'),
(514, 35, 'Academic Analytics', 'analytics.php'),
(515, 35, 'Financial Analytics', 'accounts.php'),
(516, 35, 'HR Analytics', 'faculty.php'),
(517, 35, 'Student Analytics', 'insights.php'),
(518, 35, 'Campus Comparison', 'rooms.php'),
(519, 35, 'Performance Scorecards', 'kpi.php'),
(520, 35, 'Predictive Analytics', 'ai_intel.php'),
(521, 35, 'Enrollment Forecasting', 'insights.php'),
(522, 35, 'Financial Forecasting', 'accounts.php'),
(523, 35, 'Resource Forecasting', 'inventory.php'),
(524, 35, 'Strategic Planning', 'kpi.php'),
(525, 35, 'What-If Simulation', 'kpi.php'),
(526, 35, 'Management Alerts', 'notifications.php'),
(527, 36, 'Data Governance Dashboard', 'security.php'),
(528, 36, 'Master Data Management', 'import.php'),
(529, 36, 'Student Master Records', 'students.php'),
(530, 36, 'Employee Master Records', 'faculty.php'),
(531, 36, 'Parent Master Records', 'users.php'),
(532, 36, 'Supplier Master Records', 'purchasing.php'),
(533, 36, 'Data Quality Management', 'import.php'),
(534, 36, 'Duplicate Detection', 'import.php'),
(535, 36, 'Data Validation', 'import.php'),
(536, 36, 'Data Dictionary', 'import.php'),
(537, 36, 'Data Catalog', 'import.php'),
(538, 36, 'Data Lineage', 'security.php'),
(539, 36, 'Data Import', 'import.php'),
(540, 36, 'Data Export', 'export_center.php'),
(541, 36, 'Data Migration', 'import.php'),
(542, 36, 'Data Retention', 'settings.php'),
(543, 36, 'Data Archiving', 'settings.php'),
(544, 37, 'Security Dashboard', 'security.php'),
(545, 37, 'User Management', 'users.php'),
(546, 37, 'Roles Management', 'roles.php'),
(547, 37, 'Permissions Management', 'roles.php'),
(548, 37, 'Menu Permissions', 'roles.php'),
(549, 37, 'Submenu Permissions', 'roles.php'),
(550, 37, 'Module Permissions', 'roles.php'),
(551, 37, 'Record-Level Permissions', 'roles.php'),
(552, 37, 'Campus-Level Permissions', 'roles.php'),
(553, 37, 'Multi-Factor Authentication', 'security.php'),
(554, 37, 'Single Sign-On', 'security.php'),
(555, 37, 'Password Policies', 'security.php'),
(556, 37, 'Login History', 'security.php'),
(557, 37, 'Active Sessions', 'security.php'),
(558, 37, 'Device Management', 'devices.php'),
(559, 37, 'IP Restrictions', 'security.php'),
(560, 37, 'Security Alerts', 'security.php'),
(561, 37, 'Audit Logs', 'security.php'),
(562, 37, 'Data Encryption', 'security.php'),
(563, 37, 'API Security', 'security.php'),
(564, 37, 'Security Incidents', 'security.php'),
(565, 38, 'Backup Dashboard', 'settings.php'),
(566, 38, 'Database Backups', 'settings.php'),
(567, 38, 'File Backups', 'settings.php'),
(568, 38, 'Automated Backups', 'settings.php'),
(569, 38, 'Backup Schedules', 'settings.php'),
(570, 38, 'Backup Encryption', 'settings.php'),
(571, 38, 'Backup Verification', 'settings.php'),
(572, 38, 'Restore Management', 'settings.php'),
(573, 38, 'Disaster Recovery', 'settings.php'),
(574, 38, 'Recovery Testing', 'settings.php'),
(575, 38, 'High Availability', 'settings.php'),
(576, 38, 'Replication Monitoring', 'settings.php'),
(577, 38, 'System Health', 'settings.php'),
(578, 38, 'Infrastructure Monitoring', 'settings.php'),
(579, 38, 'Recovery Reports', 'reports.php'),
(580, 39, 'System Dashboard', 'settings.php'),
(581, 39, 'General Settings', 'settings.php'),
(582, 39, 'Institution Profile', 'settings.php'),
(583, 39, 'Campus Settings', 'settings.php'),
(584, 39, 'Academic Settings', 'settings.php'),
(585, 39, 'Financial Settings', 'settings.php'),
(586, 39, 'HR Settings', 'settings.php'),
(587, 39, 'Attendance Settings', 'settings.php'),
(588, 39, 'Examination Settings', 'settings.php'),
(589, 39, 'Notification Settings', 'settings.php'),
(590, 39, 'Email Settings', 'settings.php'),
(591, 39, 'SMS Settings', 'settings.php'),
(592, 39, 'Payment Settings', 'settings.php'),
(593, 39, 'Language Settings', 'settings.php'),
(594, 39, 'Localization', 'settings.php'),
(595, 39, 'Theme Settings', 'settings.php'),
(596, 39, 'Menu Management', 'menu_map.php'),
(597, 39, 'Submenu Management', 'menu_map.php'),
(598, 39, 'Dashboard Configuration', 'settings.php'),
(599, 39, 'Custom Fields', 'settings.php'),
(600, 39, 'Numbering Settings', 'settings.php'),
(601, 39, 'System Parameters', 'settings.php'),
(602, 40, 'User Dashboard', 'users.php'),
(603, 40, 'All Users', 'users.php'),
(604, 40, 'Add User', 'users.php'),
(605, 40, 'User Profiles', 'users.php'),
(606, 40, 'User Groups', 'roles.php'),
(607, 40, 'Role Assignment', 'roles.php'),
(608, 40, 'Account Activation', 'users.php'),
(609, 40, 'Account Suspension', 'users.php'),
(610, 40, 'Password Management', 'security.php'),
(611, 40, 'Password Expiration', 'security.php'),
(612, 40, 'Account Recovery', 'security.php'),
(613, 40, 'User Login History', 'security.php'),
(614, 40, 'User Activity', 'security.php'),
(615, 40, 'User Access Requests', 'users.php'),
(616, 41, 'Website Dashboard', 'blog.php'),
(617, 41, 'Homepage Management', 'blog.php'),
(618, 41, 'About Us', 'blog.php'),
(619, 41, 'Academic Programs', 'courses.php'),
(620, 41, 'Departments', 'faculty.php'),
(621, 41, 'News', 'blog.php'),
(622, 41, 'Blog', 'blog.php'),
(623, 41, 'Events', 'events.php'),
(624, 41, 'Photo Gallery', 'social.php'),
(625, 41, 'Video Gallery', 'social.php'),
(626, 41, 'Publications', 'blog.php'),
(627, 41, 'Downloads', 'documents.php'),
(628, 41, 'Website Pages', 'blog.php'),
(629, 41, 'Website Menus', 'menu_map.php'),
(630, 41, 'SEO Settings', 'settings.php'),
(631, 41, 'Website Settings', 'settings.php'),
(632, 42, 'Help Center', 'helpdesk.php'),
(633, 42, 'User Documentation', 'helpdesk.php'),
(634, 42, 'Video Tutorials', 'helpdesk.php'),
(635, 42, 'Frequently Asked Questions', 'helpdesk.php'),
(636, 42, 'Support Tickets', 'ticket_board.php'),
(637, 42, 'Technical Support', 'helpdesk.php'),
(638, 42, 'System Announcements', 'notices.php'),
(639, 42, 'Contact Support', 'helpdesk.php'),
(640, 42, 'Feedback', 'polls.php'),
(641, 43, 'Audit Dashboard', 'security.php'),
(642, 43, 'System Audit Logs', 'security.php'),
(643, 43, 'User Activity Logs', 'security.php'),
(644, 43, 'Financial Audit', 'accounts.php'),
(645, 43, 'Academic Audit', 'exams.php'),
(646, 43, 'HR Audit', 'faculty.php'),
(647, 43, 'Data Access Logs', 'security.php'),
(648, 43, 'Permission Change History', 'security.php'),
(649, 43, 'Compliance Monitoring', 'security.php'),
(650, 43, 'Risk Register', 'security.php'),
(651, 43, 'Incident Reports', 'security.php'),
(652, 43, 'Audit Reports', 'reports.php'),
(653, 44, 'My Profile', 'sign.php'),
(654, 44, 'Account Settings', 'sign.php'),
(655, 44, 'Change Password', 'sign.php'),
(656, 44, 'My Sessions', 'security.php'),
(657, 44, 'Help & Support', 'helpdesk.php'),
(658, 44, 'Logout', 'sign.php');

-- --------------------------------------------------------

--
-- Table structure for table `notices`
--

DROP TABLE IF EXISTS `notices`;
CREATE TABLE IF NOT EXISTS `notices` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `body` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `audience` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'all',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `pinned` tinyint(1) NOT NULL DEFAULT '0',
  `expires_on` date DEFAULT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
CREATE TABLE IF NOT EXISTS `notifications` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `attendance_id` bigint UNSIGNED DEFAULT NULL,
  `guardian_id` int UNSIGNED DEFAULT NULL,
  `channel` enum('sms','email') COLLATE utf8mb4_unicode_ci NOT NULL,
  `destination` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL,
  `message` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` enum('pending','sent','failed') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `attempts` tinyint UNSIGNED NOT NULL DEFAULT '0',
  `error` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `sent_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`),
  KEY `attendance_id` (`attendance_id`),
  KEY `guardian_id` (`guardian_id`),
  KEY `idx_notify_status` (`status`,`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=105 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `notifications`
--

INSERT INTO `notifications` (`id`, `attendance_id`, `guardian_id`, `channel`, `destination`, `message`, `status`, `attempts`, `error`, `created_at`, `sent_at`) VALUES
(1, 1, NULL, 'sms', '+251911200101', 'Abel Tesfaye entered Addis Bright Academy at 11:12 AM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 11:12:29', '2026-12-16 11:12:29'),
(2, 1, NULL, 'email', 'tesfaye.b@example.com', 'Abel Tesfaye entered Addis Bright Academy at 11:12 AM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 11:12:29', '2026-12-16 11:12:29'),
(3, 2, NULL, 'sms', '+251911200101', 'Abel Tesfaye left Addis Bright Academy at 11:21 AM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 11:21:42', '2026-12-16 11:21:42'),
(4, 2, NULL, 'email', 'tesfaye.b@example.com', 'Abel Tesfaye left Addis Bright Academy at 11:21 AM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 11:21:42', '2026-12-16 11:21:42'),
(5, 3, NULL, 'sms', '+251922200102', 'Selam Girma entered Addis Bright Academy at 01:34 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 13:34:43', '2026-12-16 13:34:43'),
(6, 4, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 01:37 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 13:37:55', '2026-12-16 13:37:55'),
(7, 4, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 01:37 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 13:37:55', '2026-12-16 13:37:55'),
(8, 5, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 04:12 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:12:29', '2026-12-16 16:12:29'),
(9, 5, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 04:12 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:12:29', '2026-12-16 16:12:32'),
(10, 6, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 04:25 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:25:31', '2026-12-16 16:25:31'),
(11, 6, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 04:25 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:25:31', '2026-12-16 16:25:36'),
(12, 7, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 04:26 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:26:14', '2026-12-16 16:26:14'),
(13, 7, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 04:26 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:26:14', '2026-12-16 16:26:18'),
(14, 8, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 04:30 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:30:27', '2026-12-16 16:30:28'),
(15, 8, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 04:30 PM on 16 Dec 2026.', 'sent', 1, NULL, '2026-12-16 16:30:27', '2026-12-16 16:30:32'),
(16, 9, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 08:07 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:07:01', '2026-12-17 08:07:01'),
(17, 9, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 08:07 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:07:01', '2026-12-17 08:07:04'),
(18, 10, NULL, 'sms', '+251922200102', 'Selam Girma left Addis Bright Academy at 08:40 AM on 17 Dec 2026.', 'pending', 3, 'AfroMessage: +251922200102 is unverified contact number. You need to verify your contacts while beta testing the system. Please verify this contact using the contact verification tool in the system. Goto list of contacts (or search this contact) and ', '2026-12-17 08:40:01', NULL),
(19, 11, NULL, 'sms', '+251922200102', 'Selam Girma entered Addis Bright Academy at 08:42 AM on 17 Dec 2026.', 'pending', 3, 'AfroMessage: +251922200102 is unverified contact number. You need to verify your contacts while beta testing the system. Please verify this contact using the contact verification tool in the system. Goto list of contacts (or search this contact) and ', '2026-12-17 08:42:03', NULL),
(20, 12, NULL, 'sms', '+251922200102', 'Selam Girma left Addis Bright Academy at 08:45 AM on 17 Dec 2026.', 'pending', 3, 'AfroMessage: +251922200102 is unverified contact number. You need to verify your contacts while beta testing the system. Please verify this contact using the contact verification tool in the system. Goto list of contacts (or search this contact) and ', '2026-12-17 08:45:30', NULL),
(21, 13, NULL, 'sms', '+251939633524', 'Selam Girma entered Addis Bright Academy at 08:48 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:48:32', '2026-12-17 08:48:32'),
(22, 14, NULL, 'sms', '+251939633524', 'Selam Girma left Addis Bright Academy at 08:51 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:51:00', '2026-12-17 08:51:00'),
(23, 15, 8, 'sms', '+251939633524', 'Selam Girma entered Addis Bright Academy at 08:51 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:51:47', '2026-12-17 08:51:47'),
(24, 15, 8, 'email', 'roberttsega@gmail.com', 'Selam Girma entered Addis Bright Academy at 08:51 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:51:47', '2026-12-17 08:51:51'),
(25, 16, 8, 'sms', '+251939633524', 'Selam Girma left Addis Bright Academy at 08:52 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:52:44', '2026-12-17 08:52:45'),
(26, 16, 8, 'email', 'roberttsega@gmail.com', 'Selam Girma left Addis Bright Academy at 08:52 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 08:52:44', '2026-12-17 08:52:48'),
(27, 17, 8, 'sms', '+251939633524', 'Selam Girma entered Addis Bright Academy at 09:56 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 09:56:45', '2026-12-17 09:56:46'),
(28, 17, 8, 'email', 'roberttsega@gmail.com', 'Selam Girma entered Addis Bright Academy at 09:56 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 09:56:45', '2026-12-17 09:56:49'),
(29, 18, 8, 'sms', '+251939633524', 'Selam Girma left Addis Bright Academy at 10:30 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 10:30:12', '2026-12-17 10:30:12'),
(30, 18, 8, 'email', 'roberttsega@gmail.com', 'Selam Girma left Addis Bright Academy at 10:30 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 10:30:12', '2026-12-17 10:30:16'),
(31, 19, 8, 'sms', '+251939633524', 'Selam Girma entered Addis Bright Academy at 10:40 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 10:40:32', '2026-12-17 10:40:32'),
(32, 19, 8, 'email', 'roberttsega@gmail.com', 'Selam Girma entered Addis Bright Academy at 10:40 AM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 10:40:32', '2026-12-17 10:40:35'),
(33, 20, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 12:58 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 12:58:58', '2026-12-17 12:58:58'),
(34, 20, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 12:58 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 12:58:58', '2026-12-17 12:59:02'),
(35, 21, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:24 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:24:38', '2026-12-17 15:24:38'),
(36, 21, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:24 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:24:38', '2026-12-17 15:24:38'),
(37, 22, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 03:24 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:24:53', '2026-12-17 15:24:53'),
(38, 22, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 03:24 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:24:53', '2026-12-17 15:24:53'),
(39, 23, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:26 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:26:44', '2026-12-17 15:26:44'),
(40, 23, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:26 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:26:44', '2026-12-17 15:26:44'),
(41, 24, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 03:37 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:37:18', '2026-12-17 15:37:19'),
(42, 24, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 03:37 PM on 17 Dec 2026.', 'sent', 3, NULL, '2026-12-17 15:37:18', '2026-12-22 17:08:44'),
(43, 25, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:38 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:38:33', '2026-12-17 15:38:33'),
(44, 25, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:38 PM on 17 Dec 2026.', 'sent', 3, NULL, '2026-12-17 15:38:33', '2026-12-22 17:08:47'),
(45, 26, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 03:38 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:38:46', '2026-12-17 15:38:46'),
(46, 26, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 03:38 PM on 17 Dec 2026.', 'sent', 3, NULL, '2026-12-17 15:38:46', '2026-12-22 17:08:49'),
(47, 27, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:46 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:46:32', '2026-12-17 15:46:33'),
(48, 27, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:46 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:46:32', '2026-12-17 15:46:35'),
(49, 28, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 03:47 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:47:12', '2026-12-17 15:47:12'),
(50, 28, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 03:47 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:47:12', '2026-12-17 15:47:15'),
(51, 29, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:47 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:47:45', '2026-12-17 15:47:45'),
(52, 29, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:47 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:47:45', '2026-12-17 15:47:50'),
(53, 30, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 03:48 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:48:33', '2026-12-17 15:48:33'),
(54, 30, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 03:48 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:48:33', '2026-12-17 15:48:36'),
(55, 31, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:48 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:48:57', '2026-12-17 15:48:57'),
(56, 31, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:48 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:48:57', '2026-12-17 15:49:00'),
(57, 32, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 03:49 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:49:16', '2026-12-17 15:49:16'),
(58, 32, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 03:49 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:49:16', '2026-12-17 15:49:19'),
(59, 33, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 03:53 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:53:02', '2026-12-17 15:53:03'),
(60, 33, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 03:53 PM on 17 Dec 2026.', 'sent', 1, NULL, '2026-12-17 15:53:02', '2026-12-17 15:53:05'),
(61, 34, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 05:35 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 05:35:40', '2026-12-19 05:35:40'),
(62, 34, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 05:35 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 05:35:40', '2026-12-19 05:35:40'),
(63, 35, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 05:40 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 05:40:41', '2026-12-19 05:40:41'),
(64, 35, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 05:40 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 05:40:41', '2026-12-19 05:40:41'),
(65, 36, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 10:38 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 10:38:42', '2026-12-19 10:38:42'),
(66, 36, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 10:38 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 10:38:42', '2026-12-19 10:38:42'),
(67, 37, NULL, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 10:38 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 10:38:56', '2026-12-19 10:38:56'),
(68, 37, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 10:38 AM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 10:38:56', '2026-12-19 10:38:56'),
(69, 38, NULL, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 01:28 PM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 13:28:56', '2026-12-19 13:28:56'),
(70, 38, NULL, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 01:28 PM on 19 Dec 2026.', 'sent', 1, NULL, '2026-12-19 13:28:56', '2026-12-19 13:28:56'),
(71, 39, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 04:51 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 16:51:34', '2026-12-22 16:51:36'),
(72, 39, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 04:51 PM on 22 Dec 2026.', 'sent', 3, NULL, '2026-12-22 16:51:34', '2026-12-22 17:08:52'),
(73, 40, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 04:53 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 16:53:51', '2026-12-22 16:53:52'),
(74, 40, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 04:53 PM on 22 Dec 2026.', 'sent', 3, NULL, '2026-12-22 16:53:51', '2026-12-22 17:08:55'),
(75, 41, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 04:55 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 16:55:01', '2026-12-22 16:55:02'),
(76, 41, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 04:55 PM on 22 Dec 2026.', 'sent', 3, NULL, '2026-12-22 16:55:01', '2026-12-22 17:09:00'),
(77, 42, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 04:57 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 16:57:19', '2026-12-22 16:57:20'),
(78, 42, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 04:57 PM on 22 Dec 2026.', 'sent', 3, NULL, '2026-12-22 16:57:19', '2026-12-22 17:09:03'),
(79, 43, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 04:57 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 16:57:44', '2026-12-22 16:57:45'),
(80, 43, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 04:57 PM on 22 Dec 2026.', 'sent', 3, NULL, '2026-12-22 16:57:44', '2026-12-22 17:09:07'),
(81, 44, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 05:04 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 17:04:17', '2026-12-22 17:04:18'),
(82, 44, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 05:04 PM on 22 Dec 2026.', 'sent', 3, NULL, '2026-12-22 17:04:17', '2026-12-22 17:09:10'),
(83, 45, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 05:07 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 17:07:31', '2026-12-22 17:07:32'),
(84, 45, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 05:07 PM on 22 Dec 2026.', 'sent', 2, NULL, '2026-12-22 17:07:31', '2026-12-22 17:09:13'),
(85, 46, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 07:41 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 19:41:59', '2026-12-22 19:42:00'),
(86, 46, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 07:41 PM on 22 Dec 2026.', 'sent', 1, NULL, '2026-12-22 19:41:59', '2026-12-22 19:42:03'),
(87, 47, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 08:10 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:10:17', '2026-12-23 08:10:18'),
(88, 47, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 08:10 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:10:17', '2026-12-23 08:10:22'),
(89, 48, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 08:19 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:19:55', '2026-12-23 08:19:56'),
(90, 48, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 08:19 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:19:55', '2026-12-23 08:20:00'),
(91, 49, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 08:24 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:24:39', '2026-12-23 08:24:40'),
(92, 49, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 08:24 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:24:39', '2026-12-23 08:24:43'),
(93, 50, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 08:28 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:28:22', '2026-12-23 08:28:23'),
(94, 50, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 08:28 AM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 08:28:22', '2026-12-23 08:28:27'),
(95, 51, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 01:28 PM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 13:28:58', '2026-12-23 13:28:59'),
(96, 51, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 01:28 PM on 23 Dec 2026.', 'sent', 1, NULL, '2026-12-23 13:28:58', '2026-12-23 13:29:03'),
(97, 52, 11, 'sms', '+251939633524', 'Abel Tesfaye left Addis Bright Academy at 08:39 AM on 24 Dec 2026.', 'sent', 1, NULL, '2026-12-24 08:39:52', '2026-12-24 08:39:53'),
(98, 52, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye left Addis Bright Academy at 08:39 AM on 24 Dec 2026.', 'sent', 1, NULL, '2026-12-24 08:39:52', '2026-12-24 08:39:56'),
(99, 53, NULL, 'sms', '+251777666024', 'zzz entered Addis Bright Academy at 09:57 AM on 24 Dec 2026.', 'pending', 1, 'AfroMessage: +251777666024 is unverified contact number. You need to verify your contacts while beta testing the system. Please verify this contact using the contact verification tool in the system. Goto list of contacts (or search this contact) and ', '2026-12-24 09:57:32', NULL),
(100, 53, NULL, 'email', 'zekyos29@gmail.com', 'zzz entered Addis Bright Academy at 09:57 AM on 24 Dec 2026.', 'sent', 1, NULL, '2026-12-24 09:57:32', '2026-12-24 09:57:38'),
(101, 54, 15, 'sms', '+251777666024', 'zzz left Addis Bright Academy at 01:32 PM on 24 Dec 2026.', 'pending', 1, 'AfroMessage: +251777666024 is unverified contact number. You need to verify your contacts while beta testing the system. Please verify this contact using the contact verification tool in the system. Goto list of contacts (or search this contact) and ', '2026-12-24 13:32:47', NULL),
(102, 54, 15, 'email', 'zekyos29@gmail.com', 'zzz left Addis Bright Academy at 01:32 PM on 24 Dec 2026.', 'sent', 1, NULL, '2026-12-24 13:32:47', '2026-12-24 13:32:51'),
(103, 55, 11, 'sms', '+251939633524', 'Abel Tesfaye entered Addis Bright Academy at 11:17 AM on 25 Dec 2026.', 'sent', 1, NULL, '2026-12-25 11:17:31', '2026-12-25 11:17:32'),
(104, 55, 11, 'email', 'zekyos25@gmail.com', 'Abel Tesfaye entered Addis Bright Academy at 11:17 AM on 25 Dec 2026.', 'sent', 1, NULL, '2026-12-25 11:17:31', '2026-12-25 11:17:36');

-- --------------------------------------------------------

--
-- Table structure for table `omr_results`
--

DROP TABLE IF EXISTS `omr_results`;
CREATE TABLE IF NOT EXISTS `omr_results` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `sheet_id` int UNSIGNED NOT NULL,
  `student_code` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `student_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `responses` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `correct` tinyint UNSIGNED NOT NULL DEFAULT '0',
  `total` tinyint UNSIGNED NOT NULL DEFAULT '0',
  `entered_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_sheet` (`sheet_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `omr_results`
--

INSERT INTO `omr_results` (`id`, `sheet_id`, `student_code`, `student_name`, `responses`, `correct`, `total`, `entered_by`, `created_at`) VALUES
(1, 1, 'stu-1001', 'Abel Tesfaye', 'ABCDC', 4, 5, 'admin', '2026-12-23 16:28:59'),
(2, 1, 'stu-1001', 'Abel Tesfaye', 'ABCDA', 5, 5, 'admin', '2026-12-23 16:29:18');

-- --------------------------------------------------------

--
-- Table structure for table `omr_sheets`
--

DROP TABLE IF EXISTS `omr_sheets`;
CREATE TABLE IF NOT EXISTS `omr_sheets` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `num_questions` tinyint UNSIGNED NOT NULL DEFAULT '30',
  `choices` tinyint UNSIGNED NOT NULL DEFAULT '4',
  `answer_key` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `omr_sheets`
--

INSERT INTO `omr_sheets` (`id`, `title`, `grade`, `num_questions`, `choices`, `answer_key`, `created_by`, `created_at`) VALUES
(1, '1', '11', 5, 4, 'ABCDA', 'admin', '2026-12-23 16:27:31'),
(2, '2', '2', 30, 4, 'ABCDABCDABCDABCDABCDABCDABCDAB', 'admin', '2026-12-23 16:29:53'),
(3, '1', '1', 30, 4, 'ABCDABCDABCDABCDABCDABCDABCDAB', 'admin', '2026-12-23 16:30:29');

-- --------------------------------------------------------

--
-- Table structure for table `online_classes`
--

DROP TABLE IF EXISTS `online_classes`;
CREATE TABLE IF NOT EXISTS `online_classes` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `platform` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Zoom',
  `meeting_url` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `class_date` date DEFAULT NULL,
  `class_time` varchar(8) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `teacher` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Scheduled',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `online_classes`
--

INSERT INTO `online_classes` (`id`, `title`, `platform`, `meeting_url`, `class_date`, `class_time`, `grade`, `teacher`, `status`, `created_by`, `created_at`) VALUES
(1, 'gg', 'Google Meet', 'https://classroom.google.com/c/OTA0MDUzMDQ3OTc0?cjc=zp2ge5uk', '2026-12-21', '', '', 'admin', 'Scheduled', 'admin', '2026-12-21 12:44:48');

-- --------------------------------------------------------

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
CREATE TABLE IF NOT EXISTS `orders` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `product_id` int UNSIGNED NOT NULL,
  `qty` int NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'New',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `password_resets`
--

DROP TABLE IF EXISTS `password_resets`;
CREATE TABLE IF NOT EXISTS `password_resets` (
  `token_hash` char(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `username` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `expires` datetime NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`token_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `payroll`
--

DROP TABLE IF EXISTS `payroll`;
CREATE TABLE IF NOT EXISTS `payroll` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `staff_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `pay_month` varchar(7) COLLATE utf8mb4_unicode_ci NOT NULL,
  `basic` decimal(10,2) NOT NULL DEFAULT '0.00',
  `allowances` decimal(10,2) NOT NULL DEFAULT '0.00',
  `deductions` decimal(10,2) NOT NULL DEFAULT '0.00',
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Unpaid',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_month` (`pay_month`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `payroll`
--

INSERT INTO `payroll` (`id`, `staff_name`, `pay_month`, `basic`, `allowances`, `deductions`, `status`, `created_by`, `created_at`) VALUES
(1, 'xx', '2026-12', 100.00, 10.00, 10.00, 'Paid', 'admin', '2026-12-17 11:38:36');

-- --------------------------------------------------------

--
-- Table structure for table `placements`
--

DROP TABLE IF EXISTS `placements`;
CREATE TABLE IF NOT EXISTS `placements` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `company` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `role_title` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `start_date` date DEFAULT NULL,
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Applied',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `polls`
--

DROP TABLE IF EXISTS `polls`;
CREATE TABLE IF NOT EXISTS `polls` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `question` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL,
  `kind` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Poll',
  `status` varchar(8) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Open',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `polls`
--

INSERT INTO `polls` (`id`, `question`, `kind`, `status`, `created_by`, `created_at`) VALUES
(1, 'asd', 'Survey', 'Open', 'admin', '2026-12-17 11:46:14');

-- --------------------------------------------------------

--
-- Table structure for table `poll_options`
--

DROP TABLE IF EXISTS `poll_options`;
CREATE TABLE IF NOT EXISTS `poll_options` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `poll_id` int UNSIGNED NOT NULL,
  `label` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `poll_id` (`poll_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `poll_votes`
--

DROP TABLE IF EXISTS `poll_votes`;
CREATE TABLE IF NOT EXISTS `poll_votes` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `poll_id` int UNSIGNED NOT NULL,
  `option_id` int UNSIGNED DEFAULT NULL,
  `answer_text` varchar(1000) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `voter` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_vote` (`poll_id`,`voter`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `poll_votes`
--

INSERT INTO `poll_votes` (`id`, `poll_id`, `option_id`, `answer_text`, `voter`, `created_at`) VALUES
(1, 1, NULL, 'a', 'admin', '2026-12-17 11:46:18');

-- --------------------------------------------------------

--
-- Table structure for table `posts`
--

DROP TABLE IF EXISTS `posts`;
CREATE TABLE IF NOT EXISTS `posts` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `kind` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'News',
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `body` text COLLATE utf8mb4_unicode_ci,
  `published` varchar(3) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Yes',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
CREATE TABLE IF NOT EXISTS `products` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` decimal(12,2) NOT NULL,
  `stock` int NOT NULL DEFAULT '0',
  `discount_pct` decimal(5,2) NOT NULL DEFAULT '0.00',
  `active` tinyint NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `purchases`
--

DROP TABLE IF EXISTS `purchases`;
CREATE TABLE IF NOT EXISTS `purchases` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `supplier` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int NOT NULL DEFAULT '1',
  `amount` decimal(10,2) NOT NULL DEFAULT '0.00',
  `ordered_on` date DEFAULT NULL,
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Requested',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `purchase_requests`
--

DROP TABLE IF EXISTS `purchase_requests`;
CREATE TABLE IF NOT EXISTS `purchase_requests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `req_no` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int NOT NULL DEFAULT '1',
  `est_amount` decimal(14,2) NOT NULL DEFAULT '0.00',
  `supplier` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Requested',
  `requester` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `po_no` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `approved_by` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `approved_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `received_on` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `note` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `question_bank`
--

DROP TABLE IF EXISTS `question_bank`;
CREATE TABLE IF NOT EXISTS `question_bank` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `subject` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `question` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `opt_a` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `opt_b` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `opt_c` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `opt_d` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `correct` char(1) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'A',
  `points` tinyint UNSIGNED NOT NULL DEFAULT '1',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  `kind` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'mcq',
  `difficulty` varchar(8) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'medium',
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Approved',
  `source` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `idx_qb` (`grade`,`subject`),
  KEY `idx_qb_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `question_bank`
--

INSERT INTO `question_bank` (`id`, `grade`, `subject`, `question`, `opt_a`, `opt_b`, `opt_c`, `opt_d`, `correct`, `points`, `created_by`, `created_at`, `kind`, `difficulty`, `status`, `source`) VALUES
(1, '', '', 'what is result of 5x+3=13', '3', '4', '2', '12', 'C', 1, 'admin', '2026-12-22 07:53:35', 'mcq', 'medium', 'Approved', 'teacher');

-- --------------------------------------------------------

--
-- Table structure for table `quizzes`
--

DROP TABLE IF EXISTS `quizzes`;
CREATE TABLE IF NOT EXISTS `quizzes` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `subject` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `pass_pct` int NOT NULL DEFAULT '50',
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Draft',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `quizzes`
--

INSERT INTO `quizzes` (`id`, `title`, `subject`, `grade`, `pass_pct`, `status`, `created_by`, `created_at`) VALUES
(1, 'zx', 'zx', '', 50, 'Published', 'admin', '2026-12-24 09:33:45');

-- --------------------------------------------------------

--
-- Table structure for table `quiz_attempts`
--

DROP TABLE IF EXISTS `quiz_attempts`;
CREATE TABLE IF NOT EXISTS `quiz_attempts` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `quiz_id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `score` decimal(8,2) NOT NULL DEFAULT '0.00',
  `total` int NOT NULL DEFAULT '0',
  `taken_at` datetime NOT NULL,
  `taken_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `quiz_id` (`quiz_id`),
  KEY `student_id` (`student_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `quiz_attempts`
--

INSERT INTO `quiz_attempts` (`id`, `quiz_id`, `student_id`, `score`, `total`, `taken_at`, `taken_by`) VALUES
(1, 1, 1, 2.00, 2, '2026-12-24 09:38:04', 'portal');

-- --------------------------------------------------------

--
-- Table structure for table `quiz_questions`
--

DROP TABLE IF EXISTS `quiz_questions`;
CREATE TABLE IF NOT EXISTS `quiz_questions` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `quiz_id` int UNSIGNED NOT NULL,
  `question` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `opt_a` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `opt_b` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `opt_c` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `opt_d` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `correct` char(1) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'A',
  PRIMARY KEY (`id`),
  KEY `quiz_id` (`quiz_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `quiz_questions`
--

INSERT INTO `quiz_questions` (`id`, `quiz_id`, `question`, `opt_a`, `opt_b`, `opt_c`, `opt_d`, `correct`) VALUES
(1, 1, '5x+3=13', '2', '4', '4', '4', 'A'),
(2, 1, 'what is the difference between  civilization and globalization', 'Civilization is a complex, organized way of life belonging to a specific society or historical era', 'globalization is the ongoing process of connecting and linking different economies, governments, and cultures across the entire world', 'civilizations are distinct human systems (often plural), and globalization is the network of cross-border ties moving between them.', 'all', 'D');

-- --------------------------------------------------------

--
-- Table structure for table `quiz_rules`
--

DROP TABLE IF EXISTS `quiz_rules`;
CREATE TABLE IF NOT EXISTS `quiz_rules` (
  `quiz_id` int UNSIGNED NOT NULL,
  `minutes` int NOT NULL DEFAULT '20',
  PRIMARY KEY (`quiz_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `quiz_sessions`
--

DROP TABLE IF EXISTS `quiz_sessions`;
CREATE TABLE IF NOT EXISTS `quiz_sessions` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `quiz_id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `started_at` datetime NOT NULL,
  `finished_at` datetime DEFAULT NULL,
  `violations` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `one_try` (`quiz_id`,`student_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `quiz_sessions`
--

INSERT INTO `quiz_sessions` (`id`, `quiz_id`, `student_id`, `started_at`, `finished_at`, `violations`) VALUES
(1, 1, 1, '2026-12-24 09:37:35', '2026-12-24 09:38:04', 0);

-- --------------------------------------------------------

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
CREATE TABLE IF NOT EXISTS `roles` (
  `slug` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `label` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `home` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`slug`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `roles`
--

INSERT INTO `roles` (`slug`, `label`, `home`) VALUES
('dir', 'Director', ''),
('finance', 'Finance', 'accounts.php'),
('hr', 'Human resources', 'faculty.php'),
('librarian', 'Librarian', 'library.php'),
('manager', 'Management', 'kpi.php'),
('parent', 'Parent', 'attendance.php'),
('reception', 'Reception', 'appointments.php'),
('security', 'Gate security', 'gate.php'),
('staff', 'Other staff', ''),
('teacher', 'Teacher', 'teach.php');

-- --------------------------------------------------------

--
-- Table structure for table `role_pages`
--

DROP TABLE IF EXISTS `role_pages`;
CREATE TABLE IF NOT EXISTS `role_pages` (
  `role` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `page` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `can_edit` tinyint NOT NULL DEFAULT '1',
  PRIMARY KEY (`role`,`page`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `role_pages`
--

INSERT INTO `role_pages` (`role`, `page`, `can_edit`) VALUES
('dir', 'accounts.php', 1),
('dir', 'admissions.php', 0),
('dir', 'ai_intel.php', 1),
('dir', 'analytics.php', 0),
('dir', 'annotate.php', 1),
('dir', 'apply.php', 0),
('dir', 'appointments.php', 1),
('dir', 'appraisals.php', 1),
('dir', 'approvals.php', 1),
('dir', 'assets.php', 1),
('dir', 'assignments.php', 1),
('dir', 'assistant.php', 1),
('dir', 'budgets.php', 1),
('dir', 'campaigns.php', 1),
('dir', 'canteen.php', 1),
('dir', 'convocation.php', 1),
('dir', 'courses.php', 1),
('dir', 'discipline.php', 1),
('dir', 'documents.php', 1),
('dir', 'ebooks.php', 1),
('dir', 'esign.php', 1),
('dir', 'events.php', 1),
('dir', 'expenses.php', 1),
('dir', 'facilities.php', 1),
('dir', 'faculty.php', 1),
('dir', 'forum.php', 1),
('dir', 'gate.php', 1),
('dir', 'helpdesk.php', 1),
('dir', 'hostel.php', 1),
('dir', 'index.php', 0),
('dir', 'insights.php', 0),
('dir', 'integrations.php', 1),
('dir', 'inventory.php', 1),
('dir', 'kpi.php', 0),
('dir', 'leads.php', 0),
('dir', 'lessons.php', 1),
('dir', 'library.php', 1),
('dir', 'liveclass.php', 1),
('dir', 'menu_map.php', 1),
('dir', 'moodle.php', 1),
('dir', 'omr.php', 1),
('dir', 'online_exam.php', 1),
('dir', 'onlineclass.php', 1),
('dir', 'payroll.php', 1),
('dir', 'placement.php', 1),
('dir', 'polls.php', 1),
('dir', 'portal_admin.php', 1),
('dir', 'posts.php', 1),
('dir', 'purchasing.php', 1),
('dir', 'questionbank.php', 1),
('dir', 'quizzes.php', 1),
('dir', 'recruitment.php', 1),
('dir', 'rooms.php', 1),
('dir', 'sales.php', 1),
('dir', 'scholarships.php', 1),
('dir', 'shop.php', 1),
('dir', 'social.php', 1),
('dir', 'studio.php', 1),
('dir', 'teach.php', 1),
('dir', 'thesis.php', 1),
('dir', 'timesheets.php', 1),
('dir', 'transcripts.php', 1),
('dir', 'visitors.php', 1),
('dir', 'whatsapp.php', 1),
('finance', 'accounts.php', 1),
('finance', 'approvals.php', 1),
('finance', 'expenses.php', 1),
('finance', 'fees.php', 1),
('finance', 'payroll.php', 1),
('finance', 'purchasing.php', 1),
('finance', 'sales.php', 1),
('finance', 'timesheets.php', 1),
('hr', 'admissions.php', 0),
('hr', 'analytics.php', 0),
('hr', 'apply.php', 0),
('hr', 'appraisals.php', 1),
('hr', 'approvals.php', 1),
('hr', 'campaigns.php', 1),
('hr', 'cards.php', 0),
('hr', 'discipline.php', 0),
('hr', 'documents.php', 1),
('hr', 'esign.php', 1),
('hr', 'events.php', 1),
('hr', 'faculty.php', 1),
('hr', 'forum.php', 1),
('hr', 'helpdesk.php', 1),
('hr', 'index.php', 0),
('hr', 'insights.php', 0),
('hr', 'kpi.php', 0),
('hr', 'leads.php', 0),
('hr', 'notices.php', 1),
('hr', 'notifications.php', 1),
('hr', 'payroll.php', 1),
('hr', 'polls.php', 1),
('hr', 'posts.php', 1),
('hr', 'recruitment.php', 1),
('hr', 'reports.php', 1),
('hr', 'scholarships.php', 0),
('hr', 'social.php', 1),
('hr', 'student.php', 0),
('hr', 'students.php', 0),
('hr', 'timesheets.php', 1),
('hr', 'whatsapp.php', 1),
('librarian', 'approvals.php', 1),
('librarian', 'ebooks.php', 1),
('librarian', 'library.php', 1),
('librarian', 'timesheets.php', 1),
('manager', 'accounts.php', 1),
('manager', 'appraisals.php', 1),
('manager', 'approvals.php', 1),
('manager', 'assets.php', 1),
('manager', 'events.php', 1),
('manager', 'helpdesk.php', 1),
('manager', 'inventory.php', 1),
('manager', 'kpi.php', 1),
('manager', 'leave.php', 1),
('manager', 'notices.php', 1),
('manager', 'recruitment.php', 1),
('manager', 'reports.php', 1),
('parent', 'attendance.php', 1),
('reception', 'admissions.php', 1),
('reception', 'appointments.php', 1),
('reception', 'approvals.php', 1),
('reception', 'cards.php', 1),
('reception', 'events.php', 1),
('reception', 'helpdesk.php', 1),
('reception', 'leads.php', 1),
('reception', 'notices.php', 1),
('reception', 'students.php', 1),
('reception', 'timesheets.php', 1),
('reception', 'whatsapp.php', 1),
('security', 'approvals.php', 1),
('security', 'attendance.php', 1),
('security', 'gate.php', 1),
('security', 'timesheets.php', 1),
('staff', 'appointments.php', 1),
('staff', 'approvals.php', 1),
('staff', 'assets.php', 1),
('staff', 'attendance.php', 1),
('staff', 'canteen.php', 1),
('staff', 'cards.php', 1),
('staff', 'convocation.php', 1),
('staff', 'courses.php', 1),
('staff', 'documents.php', 1),
('staff', 'ebooks.php', 1),
('staff', 'esign.php', 1),
('staff', 'events.php', 1),
('staff', 'face.php', 1),
('staff', 'facilities.php', 1),
('staff', 'faculty.php', 1),
('staff', 'forum.php', 1),
('staff', 'gate.php', 1),
('staff', 'helpdesk.php', 1),
('staff', 'hostel.php', 1),
('staff', 'inventory.php', 1),
('staff', 'kpi.php', 1),
('staff', 'leads.php', 1),
('staff', 'leave.php', 1),
('staff', 'library.php', 1),
('staff', 'notices.php', 1),
('staff', 'notifications.php', 1),
('staff', 'onlineclass.php', 1),
('staff', 'placement.php', 1),
('staff', 'polls.php', 1),
('staff', 'posts.php', 1),
('staff', 'reports.php', 1),
('staff', 'social.php', 1),
('staff', 'students.php', 1),
('staff', 'timesheets.php', 1),
('staff', 'timetable.php', 1),
('staff', 'transport.php', 1),
('staff', 'whatsapp.php', 1),
('teacher', 'annotate.php', 1),
('teacher', 'approvals.php', 1),
('teacher', 'helpdesk.php', 1),
('teacher', 'online_exam.php', 1),
('teacher', 'teach.php', 1),
('teacher', 'timesheets.php', 1);

-- --------------------------------------------------------

--
-- Table structure for table `routes`
--

DROP TABLE IF EXISTS `routes`;
CREATE TABLE IF NOT EXISTS `routes` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `vehicle` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `driver` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `driver_phone` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `fee` decimal(10,2) NOT NULL DEFAULT '0.00',
  `capacity` int NOT NULL DEFAULT '0',
  `plate` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `active` tinyint NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `route_students`
--

DROP TABLE IF EXISTS `route_students`;
CREATE TABLE IF NOT EXISTS `route_students` (
  `student_id` int UNSIGNED NOT NULL,
  `route_id` int UNSIGNED NOT NULL,
  `stop` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`student_id`),
  KEY `route_id` (`route_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `sales`
--

DROP TABLE IF EXISTS `sales`;
CREATE TABLE IF NOT EXISTS `sales` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `sold_on` date NOT NULL,
  `item` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int NOT NULL DEFAULT '1',
  `amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `buyer` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Paid',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `sales`
--

INSERT INTO `sales` (`id`, `sold_on`, `item`, `qty`, `amount`, `buyer`, `status`, `created_by`, `created_at`) VALUES
(1, '2026-12-23', '400', 1, 200000.00, 'ME', 'Paid', 'admin', '2026-12-23 08:42:11');

-- --------------------------------------------------------

--
-- Table structure for table `scholarships`
--

DROP TABLE IF EXISTS `scholarships`;
CREATE TABLE IF NOT EXISTS `scholarships` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_id` int UNSIGNED NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `period` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Active',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_sch_student` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `social_posts`
--

DROP TABLE IF EXISTS `social_posts`;
CREATE TABLE IF NOT EXISTS `social_posts` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `platform` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Facebook',
  `caption` text COLLATE utf8mb4_unicode_ci,
  `post_date` date DEFAULT NULL,
  `link` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Planned',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `staff_time`
--

DROP TABLE IF EXISTS `staff_time`;
CREATE TABLE IF NOT EXISTS `staff_time` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `username` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `clock_in` datetime NOT NULL,
  `clock_out` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user_time` (`username`,`clock_in`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `staff_time`
--

INSERT INTO `staff_time` (`id`, `username`, `clock_in`, `clock_out`) VALUES
(1, 'admin', '2026-12-17 11:35:53', '2026-12-17 11:35:57'),
(2, 'lib', '2026-12-22 13:26:08', '2026-12-22 13:26:12'),
(3, 'lib', '2026-12-22 13:26:13', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `store_orders`
--

DROP TABLE IF EXISTS `store_orders`;
CREATE TABLE IF NOT EXISTS `store_orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `buyer` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `contact` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `student_code` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'New',
  `total` decimal(14,2) NOT NULL DEFAULT '0.00',
  `paid_method` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `note` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `paid_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `store_order_items`
--

DROP TABLE IF EXISTS `store_order_items`;
CREATE TABLE IF NOT EXISTS `store_order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int NOT NULL DEFAULT '1',
  `unit_price` decimal(14,2) NOT NULL DEFAULT '0.00',
  PRIMARY KEY (`id`),
  KEY `idx_soi_order` (`order_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `students`
--

DROP TABLE IF EXISTS `students`;
CREATE TABLE IF NOT EXISTS `students` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `code` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `full_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `photo` varchar(60) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_inside` tinyint(1) NOT NULL DEFAULT '0',
  `active` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `idx_name` (`full_name`),
  KEY `idx_student_inside` (`is_inside`,`active`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `students`
--

INSERT INTO `students` (`id`, `code`, `full_name`, `grade`, `photo`, `is_inside`, `active`, `created_at`) VALUES
(1, 'STU-1001', 'Abel Tesfaye', 'Grade 7', '7d981f047d21af814853c531.jpg', 1, 1, '2026-12-16 10:18:40'),
(2, 'STU-1002', 'Selam Girma', 'Grade 8', NULL, 0, 1, '2026-12-16 10:18:40'),
(3, 'ADM-260002', 'zzz', 'Grade 7', NULL, 0, 1, '2026-12-22 10:50:16'),
(4, 'ADM-260003', 'student robert', 'Grade 7', NULL, 0, 1, '2026-12-24 09:56:10');

-- --------------------------------------------------------

--
-- Table structure for table `student_pins`
--

DROP TABLE IF EXISTS `student_pins`;
CREATE TABLE IF NOT EXISTS `student_pins` (
  `student_id` int UNSIGNED NOT NULL,
  `pin_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `student_pins`
--

INSERT INTO `student_pins` (`student_id`, `pin_hash`) VALUES
(1, '$2b$10$9XzOXLscgWyCfeJZzKt72e5qZyt8hhAjVJdRcRzJ5yEyf9uYu5Ijq');

-- --------------------------------------------------------

--
-- Table structure for table `student_profiles`
--

DROP TABLE IF EXISTS `student_profiles`;
CREATE TABLE IF NOT EXISTS `student_profiles` (
  `student_id` int UNSIGNED NOT NULL,
  `gender` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `dob` date DEFAULT NULL,
  `admitted` date DEFAULT NULL,
  `address` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `medical` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `student_profiles`
--

INSERT INTO `student_profiles` (`student_id`, `gender`, `dob`, `admitted`, `address`, `medical`) VALUES
(1, 'male', NULL, NULL, '', ''),
(3, 'Male', '2017-02-01', '2026-12-22', 'add', ''),
(4, 'Male', '2000-04-24', '2026-12-24', 'addis ababa', '');

-- --------------------------------------------------------

--
-- Table structure for table `studio_forms`
--

DROP TABLE IF EXISTS `studio_forms`;
CREATE TABLE IF NOT EXISTS `studio_forms` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `title` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `fields` text COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `studio_records`
--

DROP TABLE IF EXISTS `studio_records`;
CREATE TABLE IF NOT EXISTS `studio_records` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `form_id` int UNSIGNED NOT NULL,
  `data` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `form_id` (`form_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `teacher_classes`
--

DROP TABLE IF EXISTS `teacher_classes`;
CREATE TABLE IF NOT EXISTS `teacher_classes` (
  `user_id` int UNSIGNED NOT NULL,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `subject` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`user_id`,`grade`,`subject`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `theses`
--

DROP TABLE IF EXISTS `theses`;
CREATE TABLE IF NOT EXISTS `theses` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `student_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `supervisor` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `due_date` date DEFAULT NULL,
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Proposal',
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `theses`
--

INSERT INTO `theses` (`id`, `student_name`, `title`, `supervisor`, `due_date`, `status`, `created_by`, `created_at`) VALUES
(1, 'xxxxxxx', 'xxxxxx', 'xxxxxxxx', NULL, 'Draft', 'admin', '2026-12-24 14:57:11');

-- --------------------------------------------------------

--
-- Table structure for table `tickets`
--

DROP TABLE IF EXISTS `tickets`;
CREATE TABLE IF NOT EXISTS `tickets` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `kind` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Helpdesk',
  `subject` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `details` text COLLATE utf8mb4_unicode_ci,
  `from_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `contact` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Open',
  `reply` text COLLATE utf8mb4_unicode_ci,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  `priority` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Normal',
  `due_at` varchar(19) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `first_reply_at` varchar(19) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `resolved_at` varchar(19) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `timetable`
--

DROP TABLE IF EXISTS `timetable`;
CREATE TABLE IF NOT EXISTS `timetable` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `grade` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `day_no` tinyint UNSIGNED NOT NULL,
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  `subject` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `teacher` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `room` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  KEY `idx_grade_day` (`grade`,`day_no`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `timetable`
--

INSERT INTO `timetable` (`id`, `grade`, `day_no`, `start_time`, `end_time`, `subject`, `teacher`, `room`) VALUES
(1, 'Grade 2', 1, '14:54:00', '19:57:00', 'ggg', '', '');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
CREATE TABLE IF NOT EXISTS `users` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `username` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'staff',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password_hash`, `role`, `created_at`) VALUES
(1, 'admin', '$2y$10$O/osgAQ4fMQ1zWdSLRTjme7C8Vkg1HDXpkgvwgYt.w8zy69Xapr9C', 'admin', '0000-00-00 00:00:00'),
(3, 'zek', '$2y$10$BABfs427TPzQMOw0JYIpgObHIMxg/yy.AWSj86r3ziPE5KljtFAdi', 'staff', '2026-12-16 11:13:03'),
(5, 'zeke', '$2b$10$7ojLUr/LvsHVoGc0QroUXuE.BqUMN6LIB2btc2NYfB8Lr1osgK2u2', 'admin', '2026-12-16 11:13:33'),
(6, 'test', '$2y$10$LclnQaNY6MVAKDLUWwEC5u9UjzzlRq.bsCUZ/vfkc8Q2hGhgQ.MKy', 'staff', '2026-12-17 14:26:55'),
(7, 'test1', '$2y$10$W6YgP0xB1ShhHisekejniur.e4qVoGAzmFYH8tFUmYHCwpyN9WQrO', 'admin', '2026-12-17 14:27:12'),
(10, 'dir', '$2b$10$BIAZrfR1RXqRYMlRGOLbV.YmPZZHS2HxwKIo1onfV.yuzn9xGWPcO', 'dir', '2026-12-22 13:11:43'),
(11, 'hrm', '$2b$10$Umv22wygTskE7hCzkvmZReiJQ2VWrWpH8wuDUpYCqmJ8VvOW5CUe2', 'hr', '2026-12-22 13:20:37'),
(12, 'lib', '$2b$10$p3f1r3tFlfO6YKtx/jgs5ODW06vjiW3Oe5l1Ver8kghx.PMTyjavy', 'librarian', '2026-12-22 13:25:30');

-- --------------------------------------------------------

--
-- Table structure for table `user_2fa`
--

DROP TABLE IF EXISTS `user_2fa`;
CREATE TABLE IF NOT EXISTS `user_2fa` (
  `username` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `secret` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `enabled` tinyint(1) NOT NULL DEFAULT '0',
  `confirmed_at` datetime DEFAULT NULL,
  `enabled_at` datetime DEFAULT NULL,
  PRIMARY KEY (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `user_2fa`
--

INSERT INTO `user_2fa` (`username`, `secret`, `enabled`, `confirmed_at`, `enabled_at`) VALUES
('admin', 'UC26A72UR3SCW237EE424YTYS765M7AU', 0, NULL, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `user_contacts`
--

DROP TABLE IF EXISTS `user_contacts`;
CREATE TABLE IF NOT EXISTS `user_contacts` (
  `username` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(160) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `vehicle_maintenance`
--

DROP TABLE IF EXISTS `vehicle_maintenance`;
CREATE TABLE IF NOT EXISTS `vehicle_maintenance` (
  `id` int NOT NULL AUTO_INCREMENT,
  `vehicle` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `service_type` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `cost` decimal(14,2) NOT NULL DEFAULT '0.00',
  `done_on` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `due_on` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `note` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_by` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` varchar(19) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `visitors`
--

DROP TABLE IF EXISTS `visitors`;
CREATE TABLE IF NOT EXISTS `visitors` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `visiting` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `purpose` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `time_in` datetime DEFAULT NULL,
  `time_out` datetime DEFAULT NULL,
  `created_by` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_visitor_in` (`time_in`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `webhooks`
--

DROP TABLE IF EXISTS `webhooks`;
CREATE TABLE IF NOT EXISTS `webhooks` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `url` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `event` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'scan',
  `secret` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `active` tinyint(1) NOT NULL DEFAULT '1',
  `last_status` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `last_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `written_answers`
--

DROP TABLE IF EXISTS `written_answers`;
CREATE TABLE IF NOT EXISTS `written_answers` (
  `question_id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `answer` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `score` decimal(6,2) DEFAULT NULL,
  PRIMARY KEY (`question_id`,`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `written_questions`
--

DROP TABLE IF EXISTS `written_questions`;
CREATE TABLE IF NOT EXISTS `written_questions` (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
  `quiz_id` int UNSIGNED NOT NULL,
  `question` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `answer` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `points` int NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`),
  KEY `quiz_id` (`quiz_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `ai_messages`
--
ALTER TABLE `ai_messages`
  ADD CONSTRAINT `ai_messages_ibfk_1` FOREIGN KEY (`conversation_id`) REFERENCES `ai_conversations` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `attendance`
--
ALTER TABLE `attendance`
  ADD CONSTRAINT `attendance_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `batch_students`
--
ALTER TABLE `batch_students`
  ADD CONSTRAINT `batch_students_ibfk_1` FOREIGN KEY (`batch_id`) REFERENCES `batches` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `batch_students_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `book_loans`
--
ALTER TABLE `book_loans`
  ADD CONSTRAINT `book_loans_ibfk_1` FOREIGN KEY (`book_id`) REFERENCES `books` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `book_loans_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `canteen_orders`
--
ALTER TABLE `canteen_orders`
  ADD CONSTRAINT `canteen_orders_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `credentials`
--
ALTER TABLE `credentials`
  ADD CONSTRAINT `credentials_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `discipline`
--
ALTER TABLE `discipline`
  ADD CONSTRAINT `discipline_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `doc_text`
--
ALTER TABLE `doc_text`
  ADD CONSTRAINT `doc_text_ibfk_1` FOREIGN KEY (`doc_id`) REFERENCES `documents` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `exam_windows`
--
ALTER TABLE `exam_windows`
  ADD CONSTRAINT `exam_windows_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `fee_invoices`
--
ALTER TABLE `fee_invoices`
  ADD CONSTRAINT `fee_invoices_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `fee_payments`
--
ALTER TABLE `fee_payments`
  ADD CONSTRAINT `fee_payments_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `forum_posts`
--
ALTER TABLE `forum_posts`
  ADD CONSTRAINT `forum_posts_ibfk_1` FOREIGN KEY (`thread_id`) REFERENCES `forum_threads` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `guardians`
--
ALTER TABLE `guardians`
  ADD CONSTRAINT `guardians_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `leaves`
--
ALTER TABLE `leaves`
  ADD CONSTRAINT `leaves_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `leave_requests`
--
ALTER TABLE `leave_requests`
  ADD CONSTRAINT `leave_requests_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `marks`
--
ALTER TABLE `marks`
  ADD CONSTRAINT `marks_ibfk_1` FOREIGN KEY (`exam_id`) REFERENCES `exams` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `marks_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `menu_items`
--
ALTER TABLE `menu_items`
  ADD CONSTRAINT `menu_items_ibfk_1` FOREIGN KEY (`menu_id`) REFERENCES `menus` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `nav_menus`
--
ALTER TABLE `nav_menus`
  ADD CONSTRAINT `nav_menus_ibfk_1` FOREIGN KEY (`group_id`) REFERENCES `nav_groups` (`id`);

--
-- Constraints for table `nav_submenus`
--
ALTER TABLE `nav_submenus`
  ADD CONSTRAINT `nav_submenus_ibfk_1` FOREIGN KEY (`menu_id`) REFERENCES `nav_menus` (`id`),
  ADD CONSTRAINT `nav_submenus_ibfk_2` FOREIGN KEY (`page`) REFERENCES `app_pages` (`page`);

--
-- Constraints for table `notifications`
--
ALTER TABLE `notifications`
  ADD CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`attendance_id`) REFERENCES `attendance` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `notifications_ibfk_2` FOREIGN KEY (`guardian_id`) REFERENCES `guardians` (`id`) ON DELETE SET NULL;

--
-- Constraints for table `omr_results`
--
ALTER TABLE `omr_results`
  ADD CONSTRAINT `omr_results_ibfk_1` FOREIGN KEY (`sheet_id`) REFERENCES `omr_sheets` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `orders`
--
ALTER TABLE `orders`
  ADD CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`);

--
-- Constraints for table `poll_options`
--
ALTER TABLE `poll_options`
  ADD CONSTRAINT `poll_options_ibfk_1` FOREIGN KEY (`poll_id`) REFERENCES `polls` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `poll_votes`
--
ALTER TABLE `poll_votes`
  ADD CONSTRAINT `poll_votes_ibfk_1` FOREIGN KEY (`poll_id`) REFERENCES `polls` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `quiz_attempts`
--
ALTER TABLE `quiz_attempts`
  ADD CONSTRAINT `quiz_attempts_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `quiz_attempts_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `quiz_questions`
--
ALTER TABLE `quiz_questions`
  ADD CONSTRAINT `quiz_questions_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `quiz_rules`
--
ALTER TABLE `quiz_rules`
  ADD CONSTRAINT `quiz_rules_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `quiz_sessions`
--
ALTER TABLE `quiz_sessions`
  ADD CONSTRAINT `quiz_sessions_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `route_students`
--
ALTER TABLE `route_students`
  ADD CONSTRAINT `route_students_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `route_students_ibfk_2` FOREIGN KEY (`route_id`) REFERENCES `routes` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `scholarships`
--
ALTER TABLE `scholarships`
  ADD CONSTRAINT `scholarships_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `student_profiles`
--
ALTER TABLE `student_profiles`
  ADD CONSTRAINT `student_profiles_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `studio_records`
--
ALTER TABLE `studio_records`
  ADD CONSTRAINT `studio_records_ibfk_1` FOREIGN KEY (`form_id`) REFERENCES `studio_forms` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `written_answers`
--
ALTER TABLE `written_answers`
  ADD CONSTRAINT `written_answers_ibfk_1` FOREIGN KEY (`question_id`) REFERENCES `written_questions` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `written_questions`
--
ALTER TABLE `written_questions`
  ADD CONSTRAINT `written_questions_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
