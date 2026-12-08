NAME = codexion
CC = cc
CFLAGS = -Wall -Wextra -Werror -pthread
INCLUDES = -Iincludes
SRCS = srcs/main.c srcs/parse.c srcs/init.c srcs/heap.c \
	srcs/heap_utils.c \
	srcs/dongle.c srcs/dongle_wait.c srcs/dongle_notify.c \
	srcs/dongle_pair.c srcs/dongle_pair_queue.c \
	srcs/dongle_pair_wait.c srcs/dongle_pair_eligibility.c \
	srcs/dongle_pair_run.c \
	srcs/routine.c srcs/monitor.c \
	srcs/routine_phase.c srcs/thread_control.c srcs/time_log.c \
	srcs/time_format.c srcs/cleanup.c
OBJS = $(SRCS:.c=.o)
TEST_BIN = tests/test_pair_eligibility
TEST_SRCS = tests/test_pair_eligibility.c srcs/dongle_pair_eligibility.c \
	srcs/heap.c srcs/heap_utils.c

all: $(NAME)

test: $(TEST_BIN)
	./$(TEST_BIN)

$(TEST_BIN): $(TEST_SRCS) includes/codexion.h
	$(CC) $(CFLAGS) $(INCLUDES) $(TEST_SRCS) -o $(TEST_BIN)

$(NAME): $(OBJS)
	$(CC) $(CFLAGS) $(OBJS) -o $(NAME)

srcs/%.o: srcs/%.c includes/codexion.h
	$(CC) $(CFLAGS) $(INCLUDES) -c $< -o $@

clean:
	rm -f $(OBJS)
	rm -f $(TEST_BIN)

fclean: clean
	rm -f $(NAME)

re: fclean all

.PHONY: all clean fclean re test

