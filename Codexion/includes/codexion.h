/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   codexion.h                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef CODEXION_H
# define CODEXION_H

# include <pthread.h>
# include <stdbool.h>
# include <time.h>

typedef unsigned long	t_seq;

typedef enum e_sched_type
{
	SCHED_POLICY_FIFO,
	SCHED_POLICY_EDF
}	t_sched_type;

typedef struct s_req
{
	int				coder_id;
	long			priority;
	unsigned long	seq;
}	t_req;

typedef struct s_heap
{
	t_req	*items;
	int		size;
	int		capacity;
}	t_heap;

typedef struct s_dongle
{
	pthread_mutex_t	mutex;
	pthread_cond_t	cond;
	bool			is_taken;
	long			available_at_ms;
	unsigned long	req_seq;
	t_heap			wait_queue;
}	t_dongle;

typedef struct s_coder
{
	pthread_t		thread;
	pthread_mutex_t	state_mutex;
	struct s_sim	*sim;
	int				id;
	int				left_id;
	int				right_id;
	int				compile_count;
	long			last_compile_start;
	bool			finished;
}	t_coder;

typedef struct s_sim
{
	int				coder_count;
	int				time_to_burnout;
	int				time_to_compile;
	int				time_to_debug;
	int				time_to_refactor;
	int				required_compiles;
	int				dongle_cooldown;
	t_sched_type	scheduler;
	long			start_ms;
	t_coder			*coders;
	t_dongle		*dongles;
	pthread_mutex_t	stop_mutex;
	pthread_mutex_t	log_mutex;
	pthread_t		monitor_thread;
	t_seq			request_seq;
	bool			stop;
	int				stop_mutex_ready;
	int				log_mutex_ready;
	int				coders_ready;
	int				dongles_ready;
	int				threads_started;
	bool			monitor_started;
}	t_sim;

typedef struct s_pair_state
{
	t_sim	*sim;
	t_coder	*coder;
	t_req	request;
	int		first_id;
	int		second_id;
}	t_pair_state;

int		parse_args(int argc, char **argv, t_sim *sim);
int		init_sim(t_sim *sim);
void	cleanup_sim(t_sim *sim);
int		run_simulation(t_sim *sim);
int		acquire_dongle(t_sim *sim, t_coder *coder, int dongle_id);
int		acquire_dongle_pair(t_sim *sim, t_coder *coder, int first_id,
			int second_id);
int		queue_pair_request(t_pair_state *pair);
void	remove_pair_request(t_pair_state *pair);
long	pair_cooldown_deadline(t_pair_state *pair, long now);
int		pair_is_eligible_head(t_sim *sim, int dongle_id, int coder_id,
			long now);
void	lock_all_dongles(t_sim *sim);
void	unlock_all_dongles(t_sim *sim);
int		attempt_pair(t_pair_state *pair);
int		claim_pair(t_pair_state *pair);
int		try_take_dongle(t_sim *sim, t_coder *coder, int dongle_id,
			t_dongle *dongle);
int		wait_on_dongle(t_dongle *dongle, long available_at, int timed);
int		wait_for_turn(t_sim *sim, t_coder *coder, int dongle_id,
			t_dongle *dongle);
void	release_dongle(t_sim *sim, int dongle_id);
void	wake_dongles(t_sim *sim);
int		sim_stopped(t_sim *sim);
long	now_ms(void);
int		smart_sleep(t_sim *sim, long duration_ms);
int		log_state(t_sim *sim, int id, const char *msg);
int		log_dongle_pair(t_sim *sim, int id);
void	log_burnout(t_sim *sim, int id);
int		write_log_line(long timestamp, int id, const char *msg);
void	report_error(const char *msg);
int		heap_push(t_heap *heap, t_req req, t_sched_type policy);
t_req	heap_pop(t_heap *heap, t_sched_type policy);
t_req	*heap_peek(t_heap *heap);
int		heap_remove(t_heap *heap, int coder_id, t_sched_type policy);
void	heap_repair(t_heap *heap, int index, t_sched_type policy);
bool	is_higher_priority(t_req a, t_req b, t_sched_type policy);
void	*monitor_routine(void *arg);
void	*coder_routine(void *arg);
int		coder_after_compile(t_sim *sim, t_coder *coder, int done);
int		start_compile(t_sim *sim, t_coder *coder);
int		record_compile(t_sim *sim, t_coder *coder);

#endif
