-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Mar 26, 2026 at 04:59 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `studentdb`
--

-- --------------------------------------------------------

--
-- Table structure for table `marks`
--

CREATE TABLE `marks` (
  `id` int(11) NOT NULL,
  `student_id` varchar(50) DEFAULT NULL,
  `subject` varchar(100) DEFAULT NULL,
  `mark` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `marks`
--

INSERT INTO `marks` (`id`, `student_id`, `subject`, `mark`) VALUES
(1, '22220099', 'ICT 111', 90),
(2, '22220099', 'ICT 112', 95),
(3, '22220099', 'ICT 113', 87),
(4, '22220099', 'ICT 114', 70),
(5, '22220099', 'ICT 115', 99),
(6, '22220099', 'PH 111', 88),
(7, '22220099', 'COM 111', 95),
(8, '22230099', 'ICT 111', 80),
(9, '22230099', 'ICT112', 75),
(10, '22230099', 'ICT 113', 50),
(11, '22230099', 'ICT 114', 45),
(12, '22230099', 'ICT 115', 100),
(13, '22230099', 'PH 111', 28),
(14, '22230099', 'COM 111', 75),
(15, '22240099', 'MESP 102', 80),
(16, '22240099', 'MEBC 101', 70),
(17, '22240099', 'MIBY 101', 70),
(18, '22240099', 'MEPA 101', 60),
(19, '22240099', 'HANP 101', 65),
(20, '22240099', 'COM 111', 45),
(21, '22240099', 'M 111', 70),
(22, '22250099', 'ICT 111', 40),
(23, '22250099', 'ICT 112', 55),
(24, '22250099', 'ICT 113', 30),
(25, '22250099', 'ICT 114', 25),
(26, '22250099', 'ICT 115', 60),
(27, '22250099', 'PH 111', 67),
(28, '22250099', 'M 111', 25),
(29, '22260099', 'ICT 111', 97),
(30, '22260099', 'ICT 112', 80),
(31, '22260099', 'ICT 113', 50),
(32, '22260099', 'ICT 114', 75),
(33, '22260099', 'ICT 115', 100),
(34, '22260099', 'PH  111', 99),
(35, '22260099', 'M  111', 95);

-- --------------------------------------------------------

--
-- Table structure for table `students`
--

CREATE TABLE `students` (
  `id` int(11) NOT NULL,
  `student_id` varchar(50) DEFAULT NULL,
  `full_name` varchar(200) DEFAULT NULL,
  `program` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `students`
--

INSERT INTO `students` (`id`, `student_id`, `full_name`, `program`) VALUES
(1, '22220099', 'Joice Banda', 'BSc.ICT'),
(2, '22230099', 'Namakau Mubita', 'BSc.ICT'),
(3, '22240099', 'George Mtonga', 'BSc.in Clinical Medicine'),
(4, '22250099', 'Justina Mwiinga', 'BSc. ICT'),
(5, '22260099', 'Charity Phiri', 'BSc.ICT');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(100) DEFAULT NULL,
  `password` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`) VALUES
(1, 'admin', 'admin123');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `marks`
--
ALTER TABLE `marks`
  ADD PRIMARY KEY (`id`),
  ADD KEY `student_id` (`student_id`);

--
-- Indexes for table `students`
--
ALTER TABLE `students`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `student_id` (`student_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `marks`
--
ALTER TABLE `marks`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=36;

--
-- AUTO_INCREMENT for table `students`
--
ALTER TABLE `students`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `marks`
--
ALTER TABLE `marks`
  ADD CONSTRAINT `marks_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
