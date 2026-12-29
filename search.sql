CREATE TABLE exercise_catalog (
    id integer PRIMARY KEY,
    title text NOT NULL,
    description text NOT NULL,
    document tsvector GENERATED ALWAYS AS
        (to_tsvector('russian', title || ' ' || description)) STORED
);
CREATE INDEX exercise_catalog_document_idx ON exercise_catalog USING gin(document);
INSERT INTO exercise_catalog (id,title,description) VALUES
(1,'Выборка','Имена всех студентов'),
(2,'Фильтрация','Имена студентов выбранной кафедры'),
(3,'Сортировка','Сортировка студентов по убыванию идентификатора'),
(4,'Агрегат','Подсчёт записей на курсы'),
(5,'Соединение','Имя студента и кафедра'),
(6,'Группировка','Число записей по каждому курсу'),
(7,'NULL','Идентификаторы студентов без оценки'),
(8,'Условие группировки','Курсы с тремя и более записями');
GRANT SELECT ON exercise_catalog TO learner;
