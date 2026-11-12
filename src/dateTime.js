function exerciseTime(value) {
  return value ? value.split('T').at(-1).slice(0, 5) : '';
}

export { exerciseTime };
